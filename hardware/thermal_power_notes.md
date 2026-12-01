# power budget and cooling notes

pre-build power math and airflow setup so the pi 5, hailo-8, screen, and audio amp dont brown out or throttle once built.

## worst-case power estimate
if everything is running wide open at the same time:

| part | rail | max current | peak watts | notes |
| :--- | :--- | :--- | :--- | :--- |
| raspberry pi 5 | 5.0v | 3.0a | 15.0w | heavy cpu load + pcie switch active |
| hailo-8 m.2 npu | 3.3v (hat) | 0.8a | 2.5w | continuous yolov8s vision inference |
| waveshare 10.1" dsi lcd (e) | 5.0v | 0.7a | 3.5w | backlight at 100% |
| tpa3116d2 stereo amp | 20.0v | 0.6a | 12.0w | music bursts into dual 4-ohm speakers |
| radar, bme680, cam, leds, dac | 3.3v / 5v | 0.3a | 1.5w | peripherals + status rgbw ring |
| total estimated peak | - | - | ~34.5w | all subsystems maxed out |

## why 20v usb-c pd + tps54560bdda carrier pcb
a standard 5v 3a (15w) phone brick will trip brownout warnings the second the speaker amp pulls peak bass current.
- `CH224K` on `orbit_carrier` triggers 20v @ 3.25a (65w) from a laptop gan brick, giving plenty of headroom over the 34.5w peak estimate.
- 20v goes straight to `J2` for the tpa3116d2 amp with a 470uf 35v low-esr cap (`C3`) on the board to soak up bass spikes.
- all 5v logic loads (pi 5 + hat + display + usb mic array) total around ~4.3a worst case, so a 3a buck regulator would run too close to limit. designed the carrier pcb around `TPS54560BDDA` (5a continuous synchronous buck, `54.9k`/`10.2k` feedback = 5.10v out) feeding dual `+5V` pins on `J3` to the pi header.

## enclosure airflow and fan curve
- total heat inside the closed shell should sit around 18-22w under load.
- rear service panel has 11 vertical exhaust slots (4 x 14mm) placed directly behind the pi 5 active cooler zone so warm air drafts upward naturally instead of sitting behind the lcd.
- 4mm desk feet raise the base off the desk so cool room air pulls in through the bottom intake slots directly across the bme680 sled before climbing past the heatsinks.

fan curve planned for `/boot/firmware/config.txt` (silent below 50c):
```ini
dtparam=fan_temp0=50000
dtparam=fan_temp0_speed=75
dtparam=fan_temp1=62000
dtparam=fan_temp1_speed=150
dtparam=fan_temp2=72000
dtparam=fan_temp2_speed=250
```
