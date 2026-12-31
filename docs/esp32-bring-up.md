# ESP32 touchscreen bring-up

The first working milestone is seeing the same SET, room temperature, mode and fan selection on the wall controller and in Home Assistant. Keep the HCWA21NEWH responsible for startup, temperature replies and button commands during this phase.

## 1 · Identify the two connectors

![Back of the dual USB ESP32-2432S028 with CN1 and P3 below the module](images/cyd.jpg)

With the USB sockets on the left, **CN1** is next to the microSD slot and **P3** is the bottom-right connector. Use matching four-pin 1.25 mm leads. Identify conductors by the PCB markings and meter readings. Cable colours and the order viewed from the plug can vary. [Board pin reference](https://github.com/witnessmenow/ESP32-Cheap-Yellow-Display/blob/main/PINS.md)

| Connector | Use now | Later |
| --- | --- | --- |
| CN1 | 3V3 and GND to breadboard | IO27 available for a room sensor |
| P3 | Leave empty during the comparator test | IO35 for the conditioned signal |
| P3 and CN1 | Leave IO22 disconnected | Candidate for a future transmitter through a suitable driver |

The panel already uses GPIO21 for the backlight and GPIO32/33 for touch. The receiver package uses a single inverted UART input on GPIO35.

**First measurement.** Keep the entire bench separate from the Hitachi. Disconnect USB, attach only the CN1 lead and secure its individually separated ends. With USB power restored, set the multimeter to DC volts, black lead in COM, red in V. Measure from GND to 3V3. Expect about +3.3 V. Stop if the polarity is reversed or the reading is closer to 5 V. Unplug USB before wiring.

## 2 · Build and test the LM393 on the bench

[Printable schematic, page 2](Hitachi-CYD.pdf) · [TI LM393 datasheet](https://www.ti.com/lit/ds/symlink/lm393.pdf)

Use one each of 4.7 kΩ, 10 kΩ, 33 kΩ, 47 kΩ and 100 kΩ, plus a 100 nF ceramic capacitor (104). Check resistor values out of circuit. The BAT85 negative clamp is for the interface before the live cable test. For a bench test use a separate AAA cell and a holder or secured leads.

Place the DIP-8 across the breadboard centre gap, looking down with the notch at the top.

```text
                  notch
               ┌───∪───┐
   OUT A     1 │       │ 8    3V3
   REF       2 │ LM393 │ 7    open
   SENSE     3 │       │ 6    REF
   GND       4 │       │ 5    GND
               └───────┘
```

With power disconnected, make these connections. The 3V3 and GND rails come from CN1. Keep the ESP32 input disconnected for these measurements.

| Node | Connections |
| --- | --- |
| Supply | Pin 8 to 3V3, pins 4 and 5 to GND. Fit 100 nF directly between pins 8 and 4 |
| REF | Join pins 2 and 6. Run 100 kΩ from 3V3 to REF and 10 kΩ from REF to GND |
| SENSE | Run 33 kΩ from pin 3 to GND. Run 47 kΩ from pin 3 to a separate breadboard row called TEST |
| OUT | Run 4.7 kΩ from pin 1 to 3V3. Leave pin 7 open |

Keep the meter black lead on breadboard GND. Power by one USB cable. Check each test with the red lead. Power down and remove the battery before changing jumpers. The 47 kΩ resistor stays between TEST and pin 3 throughout.

| Test | Pin 2 | Pin 3 | Pin 1 |
| --- | ---: | ---: | ---: |
| TEST connected to GND | ≈0.30 V | ≈0 V | Below 0.3 V |
| Ground jumper removed, AAA minus to GND, AAA plus to TEST | ≈0.30 V | 0.4125 × battery voltage, about 0.62 V for 1.5 V | Near 3.3 V |
| Battery removed, TEST back to GND | ≈0.30 V | ≈0 V | Below 0.3 V |

Only proceed if pin 1 switches cleanly in both directions. The AAA checks the static threshold. We still need to check the edges at serial speed. Remove the battery after the test. With USB unplugged, connect pin 1 to P3 IO35 for reception. TEST stays grounded until a signal source replaces that jumper.

## 3 · Add the receiver to the existing ESPHome panel

Back up the working device YAML. In the same ESPHome directory as the device YAML place [primairy.h](../protocol/esphome/primairy.h) and [primairy-cyd-rx.yaml](../protocol/esphome/primairy-cyd-rx.yaml). Use the Home Assistant file editor or Studio Code Server to copy these files. Add this top-level entry to the existing device file. If it already has a `packages` section, add only the indented line.

```yaml
packages:
  primairy: !include primairy-cyd-rx.yaml
```

Use **Validate** in ESPHome Device Builder. Check that the existing display, touch, weather and blind controls still appear in the configuration. Build the firmware and check flash usage before installing over the existing OTA connection. After installation verify that the dashboard still works. To revert, remove the package entry and reinstall the saved configuration.

The package publishes five entities through the existing API. Temperatures expire after five seconds without valid normal status. Text fields expire to `No data`. For heat, it masks the fan bits before interpreting `04` as OFF and `06` as ON. The relay captures verified these codes with automatic fan. The ESP32 logs the raw state byte on changes so other fan selections can be checked on the unit. Other modes report `Unverified` for power.

ESPHome 2026.12.2 generated source with the supplied ILI9342, XPT2046 and LVGL configuration using placeholder Wi-Fi values. The generated receive callback was compiled on a computer with stand-in sensors. All 1,843 normal statuses across six Kingst recordings produced the expected room, SET and power classifications. Firmware compilation for the board and live checks are pending. ESPHome flagged the existing GPIO2 and GPIO15 display strapping pins and deprecated ili9xxx driver.

## 4 · Validate the yellow wire

Review the [electrical notes](hardware.md) first. The comparator shares ground. Verify isolation and the complete power and ground arrangement before linking the two systems. Repeat the yellow-wire measurement at matching ×10 settings, including idle, high and any overshoot. Check the divided input against the LM393 operating range.

With the equipment de-energised and absence of voltage verified, fit the BAT85 anode to GND and band to pin 3. **Remove the TEST-to-ground jumper before attaching yellow.** Connect the verified J2 black reference to circuit GND and tap yellow at TEST through the existing 47 kΩ input path to pin 3. Keep the original four-wire wall connection intact. Red and blue have no connection to the breadboard.

After safe power restoration, verify that the comparator output follows the input at 3.3 V logic levels. Compare Home Assistant with the wall at rest, change FAN one step and back, then change SET by 1 °C and back. Confirm stable readings for ten minutes and that the existing UI remains responsive. Check the stale-data behaviour separately on the bench.

With the ESPHome logger at DEBUG, filter the logs by `primairy.rx` to investigate undecoded traffic. `Valid frame without decoder` means the frame passed the length and checksum checks. It can include acknowledgements or startup messages that the state reader does not use. Checksum, length, escape and truncation failures have separate labels. Bytes outside the frame format are grouped until the next delimiter or 32 bytes. Standard room queries and decoded statuses do not generate diagnostic lines. Diagnostics show up to 64 bytes per line and limit each category to one line every two seconds per reader. The skipped count indicates suppression since the previous line in that category.

The P3 receiver observes only the yellow wire. These diagnostics cannot count traffic that the electrical interface or UART failed to receive. Use the two-channel logic analyser when comparing messages in both directions or investigating missing data.

## 5 · Plan control after reception works

- Add the [local touchscreen pages](#optional-touchscreen-pages) and a room sensor, then compare readings with the backlight on and off.
- Characterise the disconnected blue line at both ends, including bias and load current. Size a dedicated driver and test it on a dummy load. A single transmitter should own the blue line.
- Validate startup and ambient replies with the original controller available for rollback. Confirm a FAN request by reading the next yellow status. ACK alone proved insufficient during the relay test.
- Check external ON/OFF priority separately before testing native power control. Preserve the existing relay function until its role and the installation settings have been verified.

## Optional touchscreen pages

The 320 × 240 Living Room panel has a new **Menjador** homepage with the existing clock and weather readings. Its **Clima** button shows the status received from the unit. Its **Persiana** button opens the original blind controls. Both pages link back to the homepage.

1. Copy [primairy-cyd-home.yaml](../protocol/esphome/primairy-cyd-home.yaml) and [primairy-cyd-ui.yaml](../protocol/esphome/primairy-cyd-ui.yaml) beside the panel YAML.
2. In the existing `lvgl.pages` list, replace only the `home_page` entry with `- !include primairy-cyd-home.yaml`. Keep the `blind_page` entry and its Home Assistant actions.
3. Add `primairy_ui: !include primairy-cyd-ui.yaml` under the panel's existing `packages` key, alongside the receiver package if it is included there.
4. Validate and compile the panel. After installation, check for `Active page: Menjador` under `primairy.ui` in the network logs. Tap both navigation buttons and check that **Inici** returns from both pages.

The home page retains the same label IDs so the existing clock, weather and blind-state callbacks continue to work. A unit that keeps sending status after its relay switches off still shows its selected mode, fan and target. The screen distinguishes this from missing status.
