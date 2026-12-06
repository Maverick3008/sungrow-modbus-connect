"""Test setup without contacting an inverter."""
from unittest.mock import AsyncMock, Mock, patch
import asyncio

from homeassistant.data_entry_flow import AbortFlow
import pytest
from custom_components.sungrow_modbus_connect.config_flow import Flow
from custom_components.sungrow_modbus_connect.registers import REGISTERS


def test_user_flow():
    asyncio.run(check_flow())


async def check_flow():
    flow = Flow()
    flow.hass = Mock()
    execute = flow.hass.async_add_executor_job = AsyncMock()
    data = dict(host=" inverter ", port=502, slave=1, interval=30, groups=["energy"])
    with patch.object(flow, "async_set_unique_id", AsyncMock()) as unique, \
         patch.object(flow, "_abort_if_unique_id_configured") as duplicate, \
         patch.object(flow, "async_show_form", side_effect=lambda **kw: kw), \
         patch.object(flow, "async_create_entry", side_effect=lambda **kw: kw):
        form = await flow.async_step_user()
        assert form["data_schema"](data) == data
        for invalid in (dict(data, host=" "), dict(data, groups=[])):
            assert (await flow.async_step_user(invalid))["errors"]["base"] == "missing_selection"
        execute.assert_not_awaited()
        execute.side_effect = OSError()
        assert (await flow.async_step_user(data))["errors"]["base"] == "cannot_connect"
        execute.side_effect = None
        result = await flow.async_step_user(data)
        assert result["data"] == dict(data, host="inverter")
        unique.assert_awaited_with("inverter:502:1")
        assert execute.await_args.args[2] == [r for r in REGISTERS if r["group"] == "energy"]
        duplicate.side_effect = AbortFlow("already_configured")
        with pytest.raises(AbortFlow):
            await flow.async_step_user(data)
        assert execute.await_count == 2
