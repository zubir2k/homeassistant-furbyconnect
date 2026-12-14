"""Tests for Furby Connect diagnostics."""
from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace

from homeassistant.components.diagnostics import REDACTED
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.furby_connect.const import DOMAIN
from custom_components.furby_connect.diagnostics import (
    async_get_config_entry_diagnostics,
)


async def test_diagnostics_redacts_identifiers(hass: HomeAssistant) -> None:
    """Test diagnostics redacts BLE address, MAC, serial, and proxy source."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Furby",
        data={CONF_ADDRESS: "AA:BB:CC:DD:EE:FF"},
        options={},
    )
    entry.runtime_data = SimpleNamespace(
        present=True,
        rssi=-62,
        source="esp32-bt-proxy-1",
        adv={"name": "Furby"},
        reachable=True,
        failures=0,
        last_error=None,
        last_success=datetime(2026, 12, 1, 12, 0, tzinfo=UTC),
        client=SimpleNamespace(
            device_info={"mac": "AA:BB:CC:DD:EE:FF", "serial": "SN-99999", "model": "F1"}
        ),
        data=SimpleNamespace(im_here=None, mode="idle"),
    )

    diag = await async_get_config_entry_diagnostics(hass, entry)

    assert diag["entry"]["data"][CONF_ADDRESS] == REDACTED
    assert diag["presence"]["source"] == REDACTED
    assert diag["device_info"]["mac"] == REDACTED
    assert diag["device_info"]["serial"] == REDACTED
    assert diag["device_info"]["model"] == "F1"
    assert diag["presence"]["awake"] is True
    assert diag["status"]["mode"] == "idle"
