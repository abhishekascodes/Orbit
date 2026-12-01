# wiring and gpio pinout

how the power rails, audio lines, and sensors wire up inside the shell so everything stays clean and doesn't hum.

## power distribution (20v pd + 5v buck)
- rear usb-c port connects into the ch224k pd trigger board (`pd_inlet_sled`). configured for 20v @ 3.25a from a 65w laptop gan adapter.
- 20v audio rail: 18 awg silicone wires run from the ch224k output straight to the tpa3116d2 amp board (`amplifier_sled`) with a 470uf 35v low-esr cap across the amp terminals to catch bass transients.
- 5v logic rail: second pair of 18 awg wires feeds the pololu d24v50f5 5v 5a buck regulator (`buck_sled`).
- pi 5 power: buck 5v output runs into gpio pin 2 (5v) and pin 6 (gnd) on the pi header instead of plugging a bulky usb-c plug into the side of the board. saves room inside the rear cover and lets me route wires underneath cleanly.

## grounding notes
- single star ground right at the negative output pad of the ch224k trigger.
- high-current speaker return current goes straight back to the 20v negative pad instead of sharing return paths with the mic array or i2c sensor wires. mixing them is how you get switching whine and cpu buzz in your speakers.

## gpio map (pi 5 40-pin header)
i2s audio dac (uda1334a -> line in on tpa3116d2):
- bclk -> gpio 18 (pin 12)
- wsel / lrck -> gpio 19 (pin 35)
- din -> gpio 21 (pin 40)
- vin -> 5v (pin 2 / buck rail), gnd -> pin 39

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

ec11 rotary encoder (top right knob):
- channel a -> gpio 17 (pin 11)
- channel b -> gpio 27 (pin 13)
- push switch -> gpio 22 (pin 15)
- common -> gnd (pin 20), using internal software pull-ups

amp control lines:
- mute -> gpio 4 (pin 7), held low during boot so speakers dont pop on power-up
- fault -> gpio 24 (pin 18), reads amp thermal/short fault status

privacy cutoff (dpdt top switch + front shutter):
- pole 1 cuts 5v power to the respeaker mic array usb feed
- pole 2 sends a sense line to gpio 23 (pin 16) pulled to 3.3v/gnd so the ui knows privacy mode is flipped on
- camera lens gets physically covered by the red sliding shutter printed on the bezel above the screen
- audio playback stays alive because the uda1334a dac runs independently from the pi i2s pins
