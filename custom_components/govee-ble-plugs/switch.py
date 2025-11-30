from __future__ import annotations

from typing import Any


from homeassistant.components.sensor import (
    SensorDeviceClass, 
        # DURATION s
        # ENERGY wh
        # VOLTAGE v
        # CURRENT a
        # POWER w
        # POWER_FACTOR pct
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass, # TOTAL_INCREASING, TOTAL, MEASUREMENT
)
from homeassistant.const import (
    # sec, wh, v, a, w, pct
    #sec
    DEVICE_CLASS_ENERGY, #wh
    DEVICE_CLASS_VOLTAGE,#v
    DEVICE_CLASS_CURRENT, #A
    #w
    PERCENTAGE,#pct # or POWER_FACTOR
    DEVICE_CLASS_POWER_FACTOR,
    UnitOfTime,
    UnitOfEnergy,
    UnitOfPower,
    UnitOfElectricPotential,
    UnitOfElectricCurrent,
)

from homeassistant.components.switch import SwitchEntity, SwitchDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import (
    AddEntitiesCallback,
)

from .const import DOMAIN
from .coordinator import GoveePlugDataUpdateCoordinator
from .entity import GoveePlugEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up govee plug based on a config entry."""
    coordinator: GoveePlugDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for port, port_name in coordinator.api.port_names():
        entities.append(GoveePlugSwitch(coordinator, entry, port, port_name))
    async_add_entities(entities)


class GoveePlugSwitch(GoveePlugEntity, SwitchEntity):
    """Govee switch class."""

    _attr_device_class = SwitchDeviceClass.OUTLET
    _attr_translation_key = "power"

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on the switch."""
        await self.coordinator.api.async_turn_on(self._port)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the switch."""
        await self.coordinator.api.async_turn_off(self._port)
        self.async_write_ha_state()

    @property
    def is_on(self) -> bool | None:
        """Return true if the switch is on."""
        return self.coordinator.api.is_on(self._port)

# I think this wants to go into sensor.py, but will that make new 'devices'?
# We want these to be exposed as 'sensors' on the same 'device', to use the UI concepts.
#
# https://developers.home-assistant.io/docs/core/entity/sensor/
class GoveePlugH5086Sensor(GoveePlugEntity, SensorEntity):
    # {
    #     'time_powered_on': time_powered_on_s,
    #     'accumulated_power': accumulated_power_wh, /10 (0.1)
    #     'voltage': voltage_v, /100 (0.01)
    #     'current': current_a, /100 (0.01)
    #     'power': power_w, /100 (0.01)
    #     'power_factor': power_factor_pct
    # }
    known = {
        'time_powered_on': SensorEntityDescription(
            key=f"time_powered_on_{UnitOfTime.SECONDS}",
            has_entity_name=True,
            name="Time Powered On",
            device_class=SensorDeviceClass.DURATION,
            # last_reset=, # N/A
            native_unit_of_measurement=UnitOfTime.SECONDS,
            state_class=SensorStateClass.TOTAL_INCREASING,
            suggested_display_precision=0, # decimal digits for display
        ),
        'accumulated_power': SensorEntityDescription(
            key=f"accumulated_power_{UnitOfEnergy.WATT_HOUR}",
            has_entity_name=True,
            name="Accumulated Power",
            device_class=SensorDeviceClass.ENERGY,
            native_unit_of_measurement=UnitOfEnergy.WATT_HOUR, # TODO is this _NATIVE_ native, or just "what we report out to HA"?
            # last_reset=, # N/A
            state_class=SensorStateClass.TOTAL_INCREASING,
            suggested_display_precision=1, # decimal digits for display
            suggested_unit_of_measurement=UnitOfEnergy.WATT_HOUR, # kWh?
            
        ),
        'voltage': SensorEntityDescription(
            key=f"voltage_{UnitOfElectricPotential.VOLT}",
            has_entity_name=True,
            name="Voltage",
            device_class=SensorDeviceClass.VOLTAGE,
            native_unit_of_measurement=UnitOfElectricPotential.VOLT,
            state_class=SensorStateClass.MEASUREMENT,
            suggested_display_precision=2, # decimal digits for display
            suggested_unit_of_measurement=UnitOfElectricPotential.VOLT,
            
        ),
        'current': SensorEntityDescription(
            key=f"current_{UnitOfElectricCurrent.AMPERE}",
            has_entity_name = True,
            name= "Current",
            device_class=SensorDeviceClass.CURRENT,
            native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
            state_class=SensorStateClass.MEASUREMENT,
            suggested_display_precision=2, # decimal digits for display
            suggested_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
            
        ),
        'power': SensorEntityDescription(
            key=f"power_{UnitOfPower.WATT}",
            has_entity_name=True,
            name="Power",
            device_class=SensorDeviceClass.POWER,
            native_unit_of_measurement=UnitOfPower.WATT,
            state_class=SensorStateClass.MEASUREMENT,
            suggested_display_precision=2, # decimal digits for display
            suggested_unit_of_measurement=UnitOfPower.WATT,
        ),
        'power_factor': SensorEntityDescription(
            key=f"power_factor_pct", # not sure we want a '%' in a key
            has_entity_name=True,
            name="Power Factor",
            device_class=SensorDeviceClass.POWER_FACTOR,
            native_unit_of_measurement=PERCENTAGE,
            state_class=SensorStateClass.MEASUREMENT,
            suggested_display_precision=0, # decimal digits for display
            suggested_unit_of_measurement=PERCENTAGE,
        ),
    }