"""Check actual state history independently of live sensor attributes."""
import pytest

from custom_components.ipp_print.coordinator import JobCoordinator


@pytest.fixture
def mock_recorder_before_hass(async_test_recorder):
    """Initialize the Recorder fixture before the auto-enabled integration."""
    return async_test_recorder


async def test_recorder_keeps_outcome_without_document_attributes(recorder_mock, hass):
    from unittest.mock import patch

    from homeassistant.components.recorder.history import get_last_state_changes
    from pytest_homeassistant_custom_component.components.recorder.common import (
        async_recorder_block_till_done,
    )

    from test_views import _setup

    entry = await _setup(hass)
    coordinator = hass.data["ipp_print"][entry.entry_id]["coordinator"]
    entity_id = "sensor.test_printer_current_job"
    with patch.object(JobCoordinator, "_ensure_poll_loop"):
        tracked = coordinator.track(job_id=17, filename="private.pdf", bytes_sent=123,
                                    warning="printer warning", requested_settings={"copies": 2})
        coordinator._mark_terminal(tracked, "completed", "job-completed-successfully")
    live = hass.states.get(entity_id)
    private = {"filename", "bytes", "requested_settings", "warning", "state_reasons",
               "recent_activity", "device_connection"}
    assert private <= live.attributes.keys()
    assert live.attributes["recent_activity"][0]["filename"] == "private.pdf"
    await hass.async_block_till_done()
    await async_recorder_block_till_done(hass)
    history = await recorder_mock.async_add_executor_job(get_last_state_changes, hass, 1, entity_id)
    stored = history[entity_id][-1]
    assert stored.state == "completed"
    assert stored.attributes["job_id"] == 17
    assert not private.intersection(stored.attributes)
