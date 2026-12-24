"""Home Assistant authentication and per-printer access policy."""
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.auth.models import Credentials
from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from pytest_homeassistant_custom_component.common import MockUser

from custom_components.ipp_print.const import DOMAIN
from custom_components.ipp_print.coordinator import JobCoordinator
from test_views import OK_RESULT, PDF, _form, _setup, _setup_two


@pytest.mark.parametrize("operation", ["print", "cancel"])
async def test_post_requires_authentication(hass, hass_client_no_auth, operation):
    await _setup(hass)
    client = await hass_client_no_auth()
    assert (await client.post(f"/api/ipp_print/{operation}")).status == 401


@pytest.mark.parametrize("explicit", [False, True])
async def test_read_only_cannot_print_or_cancel(hass, hass_client, hass_read_only_access_token, explicit):
    entry = await _setup(hass)
    live = hass.data[DOMAIN][entry.entry_id]
    client = await hass_client(hass_read_only_access_token)
    target = {"entity_id": "sensor.test_printer_current_job"} if explicit else {}
    with patch.object(live["client"], "print_job") as submit, \
            patch.object(live["coordinator"], "knows") as lookup:
        for response in (
            await client.post("/api/ipp_print/print", data=_form(PDF, **target)),
            await client.post("/api/ipp_print/cancel", json={"job_id": 42, **target}),
        ):
            assert response.status == 403
            assert "doc.pdf" not in await response.text()
        submit.assert_not_called()
        lookup.assert_not_called()


async def test_selected_printer_permissions(hass, hass_client, hass_admin_user):
    await _setup_two(hass)
    client = await hass_client()
    target = "sensor.test_printer_current_job_2"
    with patch.object(hass_admin_user.permissions, "check_entity",
                      side_effect=lambda sensor, policy: sensor != target) as check:
        response = await client.get("/api/ipp_print/capabilities", params={"entity_id": target})
        assert response.status == 403
        check.assert_called_with(target, POLICY_READ)
        response = await client.post("/api/ipp_print/print", data=_form(PDF, entity_id=target))
        assert response.status == 403
        check.assert_called_with(target, POLICY_CONTROL)
        response = await client.post("/api/ipp_print/cancel", json={"job_id": 42, "entity_id": target})
        assert response.status == 403
        check.assert_called_with(target, POLICY_CONTROL)


async def test_read_only_rejected_before_document_admission(hass, hass_client, hass_read_only_access_token):
    await _setup(hass)
    client = await hass_client(hass_read_only_access_token)
    with patch("custom_components.ipp_print._document_slot") as slot:
        assert (await client.post("/api/ipp_print/print", data=_form(PDF))).status == 403
        slot.assert_not_called()


async def test_ordinary_controller_can_print_and_cancel(hass, hass_client):
    entry = await _setup(hass)
    user = MockUser(groups=[await hass.auth.async_get_group(GROUP_ID_USER)]).add_to_hass(hass)
    assert not user.is_admin
    credential = Credentials(auth_provider_type="homeassistant", auth_provider_id=None,
                             data={"username": "controller"}, is_new=False)
    user.credentials.append(credential)
    refresh = await hass.auth.async_create_refresh_token(
        user, "https://example.com/", credential=credential
    )
    client = await hass_client(hass.auth.async_create_access_token(refresh))
    printer = hass.data[DOMAIN][entry.entry_id]["client"]
    with patch.object(printer, "print_job", AsyncMock(return_value=OK_RESULT)), \
            patch.object(JobCoordinator, "_ensure_poll_loop"), \
            patch.object(printer, "cancel_job", AsyncMock(return_value=0)):
        assert (await client.post("/api/ipp_print/print", data=_form(PDF))).status == 200
        assert (await client.post("/api/ipp_print/cancel", json={"job_id": 42})).status == 200


@pytest.mark.parametrize("caller", ["unknown", "readonly", "controller", "admin", "system"])
async def test_host_file_policy(
    hass, hass_admin_user, hass_read_only_user, tmp_path, caller
):
    from homeassistant.core import Context
    from homeassistant.exceptions import Unauthorized

    entry = await _setup(hass)
    controller = MockUser(groups=[await hass.auth.async_get_group(GROUP_ID_USER)]).add_to_hass(hass)
    user_id = {"unknown": "missing", "readonly": hass_read_only_user.id,
               "controller": controller.id, "admin": hass_admin_user.id, "system": None}[caller]
    path = tmp_path / "private.pdf"
    path.write_bytes(PDF)
    hass.config.allowlist_external_dirs = {str(tmp_path)}
    printer = hass.data[DOMAIN][entry.entry_id]["client"]
    with patch.object(printer, "print_job", AsyncMock(return_value=OK_RESULT)) as submit, \
            patch.object(JobCoordinator, "_ensure_poll_loop"):
        call = hass.services.async_call(
            DOMAIN, "print_file", {"path": str(path)}, blocking=True,
            return_response=True, context=Context(user_id=user_id, parent_id="trigger"),
        )
        if caller in ("admin", "system"):
            assert (await call)["job_id"] == 42
            submit.assert_awaited_once()
        else:
            with patch("custom_components.ipp_print._read_submission_file") as read:
                with pytest.raises(Unauthorized):
                    await call
                read.assert_not_called()
            submit.assert_not_awaited()
