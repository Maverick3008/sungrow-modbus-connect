"""Integration checks against the installed Home Assistant version."""
import importlib
import json
from pathlib import Path


def test_integration():
    root = Path("custom_components/sungrow_modbus_connect")
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["domain"] == root.name
    assert manifest["version"] and manifest["name"]
    for path in root.rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))
    package = "custom_components." + root.name
    integration = importlib.import_module(package)
    assert callable(integration.async_setup_entry)
    if manifest.get("config_flow"):
        flow = importlib.import_module(package + ".config_flow")
        assert any(hasattr(cls, "async_step_user") for cls in vars(flow).values() if isinstance(cls, type))
    for platform in ("sensor", "binary_sensor", "switch", "button", "number", "select"):
        if (root / (platform + ".py")).is_file():
            importlib.import_module(package + "." + platform)


def test_modbus_decoding():
    from custom_components.sungrow_modbus_connect.client import decode
    from custom_components.sungrow_modbus_connect.registers import REGISTERS

    regs = {reg["address"]: reg for reg in REGISTERS}
    assert decode(bytes.fromhex("007b"), regs[13001]) == 12.3
    assert decode(bytes.fromhex("02ee"), regs[13028]) == 75.0
    assert decode(bytes.fromhex("ff9c ffff"), regs[13009]) == -100
    assert decode(bytes.fromhex("0002 0001"), regs[13002]) == 65538
