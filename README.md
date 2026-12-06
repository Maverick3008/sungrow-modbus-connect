# Sungrow Modbus Connect

Experimental read-only Home Assistant integration based on 101 exported ioBroker input registers. Exact inverter model unverified.

Copy `custom_components/sungrow_modbus_connect` into Home Assistant `/config/custom_components`, restart, add integration in Settings > Devices & services. Enter host, port 502, unit ID 1 and choose sensor groups. Stop competing clients for initial testing.

Uses FC04, direct addresses, contiguous blocks and one configurable polling interval (default 30 seconds). No write operations. Register definitions follow the export; register 5032 assumes scale 1, 4999 uses high byte, 13026 retains offset 1. Validate these and energy counter scaling against actual device data. Unsupported registers can cause polling failure; select fewer groups if needed. Not tested on a running Home Assistant or inverter.

For HACS, add this repository as a custom repository of type **Integration**.

## Setup and removal

Select at least one group. Setup reads all selected blocks once. If a device
rejects a register, check its register map and select supported groups only.
The same host, port and unit ID can only be configured once. Existing entries
keep their sensor identifiers and polling intervals.

To remove the integration, open Settings → Devices & services → Sungrow Modbus
Connect, open the entry menu and select Delete. Then remove the downloaded
integration in HACS or remove its custom component directory and restart.
