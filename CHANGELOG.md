# Changelog

## 0.1.1

- Validate the selected register groups during setup instead of probing an unrelated register.
- Reject empty groups and blank hosts. Trim surrounding host whitespace.
- Keep the coordinator on the config entry. Sensor IDs and register definitions are unchanged.
