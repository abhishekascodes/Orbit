# wiring and gpio pinout

how the custom `orbit_carrier` pcb, pi 5 header, audio amp, and sensor harnesses plug together inside the chassis.

## carrier pcb power routing (`hardware/pcb/orbit_carrier.kicad_sch`)
- `J1` usb-c pd input goes through `F1` (4a fuse) into `U1` (`CH224K`). `R1` (6.8k on `CFG1`) requests 20v @ 3.25a from a 65w laptop gan charger.
- 20v audio rail: `C3` (470uf 35v radial cap) buffers transients directly before `J2` (`AMP_20V_OUT` jst-xh 2-pin) feeds the tpa3116d2 amp board.
- 5.1v 5a logic rail: `U2` (`TPS54560BDDA` + `L1` 10uh inductor + `D1` B540C schottky, feedback `54.9k` / `10.2k`) outputs 5.10v to `J3` pins 1-2 (`+5V` x2).
- pi 5 power + i2s cable (`J3` 6-pin jst-xh): runs `+5V` (pin 2 & pin 4), `GND` (pin 6), and i2s signals straight to the 40-pin header so no bulky usb-c plug sticks out inside the shell.

## grounding notes
- `orbit_carrier` uses full `F.Cu` and `B.Cu` ground pours stitched with vias.
- high-current speaker return current flows straight back from `J2` into `C3` and the usb-c negative pads on the carrier board, keeping digital/amp return loops away from the mic array and analog `UDA1334ATS` audio section (which gets its own quiet 3.3v rail from `U4` `AMS1117-3.3`).

## gpio map (pi 5 40-pin header)
i2s audio dac (carrier `J3` -> `U3 UDA1334ATS` -> `J4` line out -> tpa3116d2):
- `I2S_BCK` -> gpio 18 (pin 12)
- `I2S_WS` -> gpio 19 (pin 35)
- `I2S_DIN` -> gpio 21 (pin 40)

bme680 (temp / humidity / voc on bottom intake sled):
- vcc -> 3.3v (pin 1)
- gnd -> gnd (pin 9)
- sda -> gpio 2 (pin 3)
- scl -> gpio 3 (pin 5)

ld2410 24ghz mmwave radar (behind front bezel plastic window):
- vcc -> 5v (pin 4)
- gnd -> gnd (pin 14)
- tx -> gpio 15 / rxd0 (pin 10)
- rx -> gpio 14 / txd0 (pin 8)
- uart runs at 256,000 baud

ec11 rotary encoder + privacy sense (carrier `J5` -> `J6` pass-through harness):
- `ENC_A` -> gpio 17 (pin 11)
- `ENC_B` -> gpio 27 (pin 13)
- `ENC_SW` -> gpio 22 (pin 15)
- `PRIV_SENSE` -> gpio 23 (pin 16)

privacy cutoff (dpdt top switch + front shutter):
- pole 1 cuts 5v power to the respeaker mic array usb feed
- pole 2 drives `PRIV_SENSE` (`J5.4`) to gpio 23 so software detects hardware privacy mode
- camera lens gets physically covered by the red sliding shutter printed on the bezel above the screen
- audio playback stays alive because `UDA1334ATS` runs right off the pi i2s pins on `orbit_carrier`
