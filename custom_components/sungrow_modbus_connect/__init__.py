from datetime import timedelta
from homeassistant.const import Platform
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .const import DOMAIN
from .client import poll
from .registers import REGISTERS
import logging
_LOGGER=logging.getLogger(__name__)
async def async_setup_entry(hass,entry):
    regs=[r for r in REGISTERS if r['group'] in entry.data['groups']]
    async def update():
        try:
            return await hass.async_add_executor_job(poll,dict(entry.data),regs)
        except (OSError,ValueError) as err:
            raise UpdateFailed(str(err)) from err
    coordinator=DataUpdateCoordinator(hass,_LOGGER,name=entry.title,update_method=update,update_interval=timedelta(seconds=entry.data['interval']))
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN,{})[entry.entry_id]=(coordinator,regs)
    await hass.config_entries.async_forward_entry_setups(entry,[Platform.SENSOR])
    return True
async def async_unload_entry(hass,entry):
    if await hass.config_entries.async_unload_platforms(entry,[Platform.SENSOR]):
        hass.data[DOMAIN].pop(entry.entry_id)
        return True
    return False
