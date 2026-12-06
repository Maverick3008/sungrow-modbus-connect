# Changelog

## 0.1.2

- Bundle a solar monitoring icon at both Home Assistant resolutions and verify its PNG dimensions in CI.

## 0.1.1

- Validate the selected register groups during setup instead of probing an unrelated register.
- Reject empty groups and blank hosts. Trim surrounding host whitespace.
- Keep the coordinator on the config entry. Sensor IDs and register definitions are unchanged.
