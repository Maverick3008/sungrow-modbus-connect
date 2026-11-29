from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from .const import DOMAIN
CLASSES={'W':SensorDeviceClass.POWER,'kW':SensorDeviceClass.POWER,'kWh':SensorDeviceClass.ENERGY,'V':SensorDeviceClass.VOLTAGE,'A':SensorDeviceClass.CURRENT,'°C':SensorDeviceClass.TEMPERATURE,'Hz':SensorDeviceClass.FREQUENCY,'var':SensorDeviceClass.REACTIVE_POWER}
TOTALS={5003,13002,13005,13012,13017,13026,13036,13040,13045}
async def async_setup_entry(hass,entry,async_add_entities):
    coordinator,regs=hass.data[DOMAIN][entry.entry_id]
    async_add_entities([RegisterSensor(coordinator,entry,r) for r in regs])
class RegisterSensor(CoordinatorEntity,SensorEntity):
    _attr_has_entity_name=True
    def __init__(self,coordinator,entry,reg):
        super().__init__(coordinator)
        self.reg=reg
        self._attr_name=reg['name']
        self._attr_unique_id=f"{entry.entry_id}_{reg['address']}"
        self._attr_device_info=DeviceInfo(identifiers={(DOMAIN,entry.entry_id)},name=entry.title,manufacturer='Sungrow')
        self._attr_native_unit_of_measurement=reg['unit'] or None
        self._attr_device_class=CLASSES.get(reg['unit'])
        if reg['address']==13022:
            self._attr_device_class=SensorDeviceClass.BATTERY
        if reg['address'] in TOTALS:
            self._attr_state_class=SensorStateClass.TOTAL_INCREASING
        elif reg['unit'] and reg['unit']!='kWh':
            self._attr_state_class=SensorStateClass.MEASUREMENT
    @property
    def native_value(self):
        return self.coordinator.data.get(self.reg['address'])
