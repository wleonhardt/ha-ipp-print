"""Exercise local-file permissions through HA's automation and script engines."""
from datetime import timedelta
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.core import Context
from homeassistant.exceptions import Unauthorized
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockUser, async_fire_time_changed

import custom_components.ipp_print as integration
from custom_components.ipp_print.const import DOMAIN
from custom_components.ipp_print.coordinator import JobCoordinator
from test_views import OK_RESULT, PDF, _setup


@pytest.mark.parametrize("workflow", [
    "scheduled", "state", "event", "manual", "automation_script", "admin_script", "user_script",
])
async def test_local_print_workflows(hass, hass_admin_user, tmp_path, workflow):
    entry = await _setup(hass)
    controller = MockUser(groups=[await hass.auth.async_get_group(GROUP_ID_USER)]).add_to_hass(hass)
    actor = hass_admin_user if workflow == "admin_script" else controller
    context = Context(user_id=actor.id)
    path = tmp_path / "report.pdf"
    path.write_bytes(PDF)
    hass.config.allowlist_external_dirs = {str(tmp_path)}
    actions = [
        {"action": "ipp_print.print_file", "data": {"path": str(path)},
         "target": {"entity_id": "sensor.test_printer_current_job"}, "response_variable": "job"},
        {"event": "print_test_result", "event_data": {"job_id": "{{ job.job_id }}"}},
    ]
    results = []
    hass.bus.async_listen("print_test_result", results.append)
    if workflow.endswith("_script"):
        assert await async_setup_component(hass, "script", {
            "script": {"print_report": {"sequence": actions}},
        })
        actions = [{"action": "script.print_report"}]

    direct = workflow in ("admin_script", "user_script")
    scheduled = (dt_util.now() + timedelta(seconds=20)).replace(microsecond=0)
    if not direct:
        if workflow == "scheduled":
            trigger = {"trigger": "time", "at": scheduled.strftime("%H:%M:%S")}
        elif workflow == "state":
            trigger = {"trigger": "state", "entity_id": "sensor.report", "to": "ready"}
        else:
            trigger = {"trigger": "event", "event_type": "report_ready"}
        assert await async_setup_component(hass, "automation", {
            "automation": [{"alias": "Print report", "triggers": [trigger], "actions": actions}],
        })
    await hass.async_block_till_done()

    printer = hass.data[DOMAIN][entry.entry_id]["client"]
    with patch.object(printer, "print_job", AsyncMock(return_value=OK_RESULT)) as submit, \
            patch.object(JobCoordinator, "_ensure_poll_loop"), \
            patch.object(integration, "_read_submission_file",
                         wraps=integration._read_submission_file) as read:
        if direct:
            call = hass.services.async_call("script", "print_report", blocking=True, context=context)
            if workflow == "user_script":
                with pytest.raises(Unauthorized):
                    await call
                await hass.async_block_till_done()
                read.assert_not_awaited()
                submit.assert_not_awaited()
                assert not results
                return
            await call
        elif workflow == "manual":
            await hass.services.async_call("automation", "trigger",
                                           {"entity_id": "automation.print_report"},
                                           blocking=True, context=context)
        elif workflow == "scheduled":
            async_fire_time_changed(hass, scheduled)
        elif workflow == "state":
            hass.states.async_set("sensor.report", "ready", context=context)
        else:
            hass.bus.async_fire("report_ready", context=context)
        await hass.async_block_till_done()
        if not direct:
            # Detach triggers, including the next daily timer on HA 2024.12.
            await hass.services.async_call(
                "automation", "turn_off", {"entity_id": "automation.print_report"}, blocking=True
            )
        read.assert_awaited_once_with(hass, str(path))
        submit.assert_awaited_once()
        assert submit.await_args.kwargs["document"] == PDF
        assert [event.data["job_id"] for event in results] == [42]
        assert results[0].context.user_id == (actor.id if direct else None)
