# Persistent receiver diagnostics

The ESPHome receiver logs unusual traffic under `primairy.rx` and sends the same observations to the Home Assistant action `shell_command.primairy_archive`. It keeps reporting the usual status sensors separately.

## Home Assistant setup

1. Copy [primairy_archive.py](../protocol/home-assistant/primairy_archive.py) and [primairy_shell_commands.yaml](../protocol/home-assistant/primairy_shell_commands.yaml) into the Home Assistant `/config` directory.
2. With no existing `shell_command` section, add `shell_command: !include primairy_shell_commands.yaml` to `configuration.yaml`. If the section already exists, merge the action into it. Validate the configuration. An initial setup may need a Core restart. Subsequent edits can be applied with `shell_command.reload`.
3. Use the updated [primairy.h](../protocol/esphome/primairy.h) in the panel firmware. The panel must have the ESPHome API service option compiled in and permission to perform Home Assistant actions. The existing Living Room panel uses that permission for its blind buttons.

Run `shell_command.primairy_archive` from Home Assistant's Actions tab with `record: unhandled.0.7E04808400` to check the writer independently of the air conditioner. This manually adds an ACK sample. The live receiver sends the same format as `kind.skipped.hex`.

## Reading the files

Open `/config/primairy-diagnostics/primairy-rx.jsonl` in the Home Assistant file explorer. Each record contains its UTC arrival time, category, skipped count and hexadecimal data. The logger keeps the active file and three older generations, each limited to 256 KiB. Known ACK and startup messages have separate labels. Standard statuses and room queries stay out of the archive.

The two-second limit per diagnostic category applies to the archive and live logs. The next accepted event reports how many entries the limiter suppressed. The file receives the full bytes available to the decoder. If Home Assistant or the API connection is unavailable, the panel does not buffer diagnostics for later delivery. Only the yellow receive wire is monitored.
