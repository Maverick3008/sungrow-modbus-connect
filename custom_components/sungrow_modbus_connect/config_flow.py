import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from .const import DOMAIN, GROUPS
from .client import poll
from .registers import REGISTERS

def schema(defaults):
    return vol.Schema({vol.Required('host', default=defaults.get('host','')): str,
        vol.Required('port', default=defaults.get('port',502)): vol.All(vol.Coerce(int),vol.Range(min=1,max=65535)),
        vol.Required('slave', default=defaults.get('slave',1)): vol.All(vol.Coerce(int),vol.Range(min=1,max=247)),
        vol.Required('interval', default=defaults.get('interval',30)): vol.All(vol.Coerce(int),vol.Range(min=5,max=3600)),
        vol.Required('groups', default=defaults.get('groups',GROUPS)): selector.SelectSelector(selector.SelectSelectorConfig(options=GROUPS,multiple=True))})

class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION=1
    async def async_step_user(self,user_input=None):
        errors={}
        if user_input is not None:
            user_input = dict(user_input)
            user_input["host"] = user_input["host"].strip()
            if not user_input["host"] or not user_input["groups"]:
                return self.async_show_form(
                    step_id="user", data_schema=schema(user_input),
                    errors={"base": "missing_selection"},
                )
            await self.async_set_unique_id(f"{user_input['host']}:{user_input['port']}:{user_input['slave']}")
            self._abort_if_unique_id_configured()
            try:
                await self.hass.async_add_executor_job(poll,user_input,[r for r in REGISTERS if r['group'] in user_input['groups']])
            except (OSError,ValueError):
                errors['base']='cannot_connect'
            else:
                return self.async_create_entry(title='Sungrow '+user_input['host'],data=user_input)
        return self.async_show_form(step_id='user',data_schema=schema(user_input or {}),errors=errors)
