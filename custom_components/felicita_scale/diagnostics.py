"""Diagnostics support for the Felicita Scale integration."""

from __future__ import annotations

from dataclasses import asdict
import re
from typing import Any

from homeassistant.components.diagnostics import REDACTED, async_redact_data
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntry

from .models import FelicitaScaleConfigEntry

TO_REDACT = {CONF_ADDRESS}


def _redact_title(entry: FelicitaScaleConfigEntry) -> str:
    """Return the entry title without the Bluetooth address.

    The title is the address itself when the scale was added by hand or did
    not advertise a name.
    """
    address = entry.data[CONF_ADDRESS]
    return re.sub(re.escape(address), REDACTED, entry.title, flags=re.IGNORECASE)


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: FelicitaScaleConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data
    data = asdict(coordinator.data) if coordinator.data else None
    if data:
        data["last_measurement"] = data["last_measurement"].isoformat()

    return {
        "entry": {
            "title": _redact_title(entry),
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": dict(entry.options),
        },
        "coordinator": {
            "connected": coordinator.is_connected,
            "notification_enabled": coordinator.notification_enabled,
            "timer_running": coordinator.timer_running,
            "precision_enabled": coordinator.precision_enabled,
            "connection_stats": coordinator.connection_stats,
        },
        "data": data,
    }


async def async_get_device_diagnostics(
    hass: HomeAssistant, entry: FelicitaScaleConfigEntry, device: DeviceEntry
) -> dict[str, Any]:
    """Return diagnostics for a device."""
    return await async_get_config_entry_diagnostics(hass, entry)
