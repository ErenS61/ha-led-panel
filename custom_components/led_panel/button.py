"""Button entities for LED Panel."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MODE_ANIMATION, MODE_WEATHER
from .coordinator import LedPanelCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        LedPanelClearButton(coordinator, entry),
        LedPanelSendTextButton(coordinator, entry),
        LedPanelStartAnimButton(coordinator, entry),
        LedPanelStopAnimButton(coordinator, entry),
        LedPanelWeatherButton(coordinator, entry),
        LedPanelAnalogClockButton(coordinator, entry),
        LedPanelAnalogClock2Button(coordinator, entry),
    ])


def _device_info(coordinator: LedPanelCoordinator) -> dict:
    return {
        "identifiers":  {(DOMAIN, coordinator.mac_address)},
        "name":         coordinator.device_name,
        "manufacturer": "BK Light",
        "model":        "iPixel Color 32×32",
    }


class LedPanelClearButton(CoordinatorEntity, ButtonEntity):
    _attr_icon = "mdi:close-circle-outline"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_clear"
        self._attr_name        = f"{coordinator.device_name} Effacer"
        self._attr_device_info = _device_info(coordinator)

    async def async_press(self) -> None:
        await self.coordinator.stop_animation()
        await self.coordinator.clear()


class LedPanelSendTextButton(CoordinatorEntity, ButtonEntity):
    _attr_icon = "mdi:send"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_send_text"
        self._attr_name        = f"{coordinator.device_name} Envoyer texte"
        self._attr_device_info = _device_info(coordinator)

    async def async_press(self) -> None:
        await self.coordinator.send_text()


class LedPanelStartAnimButton(CoordinatorEntity, ButtonEntity):
    _attr_icon = "mdi:play"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_start_anim"
        self._attr_name        = f"{coordinator.device_name} Lancer animation"
        self._attr_device_info = _device_info(coordinator)

    async def async_press(self) -> None:
        self.coordinator.mode = MODE_ANIMATION
        await self.coordinator.start_animation(
            self.coordinator.anim_name,
            self.coordinator.anim_fps,
        )


class LedPanelStopAnimButton(CoordinatorEntity, ButtonEntity):
    _attr_icon = "mdi:stop"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_stop_anim"
        self._attr_name        = f"{coordinator.device_name} Stopper animation"
        self._attr_device_info = _device_info(coordinator)

    async def async_press(self) -> None:
        await self.coordinator.stop_animation()
        await self.coordinator.clear()


class LedPanelWeatherButton(CoordinatorEntity, ButtonEntity):
    _attr_icon = "mdi:weather-cloudy"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_show_weather"
        self._attr_name        = f"{coordinator.device_name} Afficher météo"
        self._attr_device_info = _device_info(coordinator)

    async def async_press(self) -> None:
        self.coordinator.mode = MODE_WEATHER
        await self.coordinator.show_weather()


class LedPanelAnalogClockButton(CoordinatorEntity, ButtonEntity):
    _attr_icon = "mdi:clock-outline"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_analog_clock"
        self._attr_name        = f"{coordinator.device_name} Horloge analogique"
        self._attr_device_info = _device_info(coordinator)

    async def async_press(self) -> None:
        await self.coordinator.start_analog_clock(square=False)


class LedPanelAnalogClock2Button(CoordinatorEntity, ButtonEntity):
    _attr_icon = "mdi:clock-time-four-outline"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_analog_clock2"
        self._attr_name        = f"{coordinator.device_name} Horloge analogique carrée"
        self._attr_device_info = _device_info(coordinator)

    async def async_press(self) -> None:
        await self.coordinator.start_analog_clock(square=True)
