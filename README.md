# orbit

hey, i'm abhishek. building my own open-source 10.1" desk assistant and smart display instead of buying an echo show or nest hub.

## why build this

normal smart displays are annoying to keep on a desk:
- they blast ads and random suggested feeds whenever you walk past them
- voice and camera streams go straight to cloud servers
- speaker sound is almost always an afterthought (tiny single driver in hollow plastic, rattling like a tin can)

what i'm building with orbit:
- runs local on a raspberry pi 5 + hailo-8 26 tops m.2 ai module on a dual m.2 hat with a 500gb nvme ssd
- physical dpdt toggle switch on the top deck kills power to the 6-mic array, plus a mechanical red sliding shutter over the camera lens (speaker playback stays working independently via an i2s dac)
- actual split 340.4 mL (~300 mL working) acoustic box under the display with two 40mm dayton full-range drivers and passive radiators on a 20v class-d amp
- 65 degree tilted 10.1" ips touchscreen (1920x1200 rotated into desktop landscape), knurled aluminum volume dial on top, and 24ghz mmwave radar so the screen wakes up when i sit down and sleeps when i walk away

## cad and enclosure

modeled the full 22-part modular enclosure in cadquery (`cad/chassis.py`) so everything prints flat in petg or asa on a standard 256mm bed and screws together with m3 heat-set inserts. zero part clashes checked across all 30 printed pieces and 20 internal hardware keepouts (`cad/export/verification.json`).

![a3 cad drawing](cad/export/orbit-10-drawings.svg)

![3d printable stl parts](docs/cad_parts_overview.png)

main enclosure details (`cad/README.md` has the full print notes):
- outer bezel is 250 x 185 x 16mm tilted back at 65 degrees, total chassis depth is 134.4mm
- top deck holds a removable raised pod for the 70mm respeaker 6-mic board (clears the angled glass underneath), ec11 volume knob, and privacy slide switch
- split speaker cartridge (`cad/acoustic_chamber.md`) has 3.2mm walls, a 1.2mm deep eva foam gasket groove, and rear passive radiator clamp plates
- rear panel has 11 vertical exhaust vents above the pi cooler, bottom 4mm desk feet so cold intake air hits the bme680 sensor sled first, and removable sleds for the amp, buck, and pd trigger

all `.step`, `.stl`, and full assembly step files (`orbit-10-fit-assembly.step` / `orbit-10-printable-assembly.step`) are in [`cad/export/`](cad/export).

## power and wiring

running a 20w stereo amp + pi 5 + 10.1" touch display off a 5v phone charger makes the pi brown out the second bass drops. so power runs off a 65w usb-c pd laptop brick:

![power distribution](docs/power_wiring_diagram.png)

- ch224k pd trigger negotiates 20v on the rear inlet sled
- 20v feeds the tpa3116d2 amp directly with a 470uf low-esr buffer cap
- pololu d24v50f5 (5v 5a synchronous buck) steps 20v down cleanly to feed the pi 5 header pins, hailo hat, and screen (~34.5w worst-case peak estimate)
- single star ground at the ch224k negative terminal keeps speaker return current away from the mic array and i2c bus

## ui and firmware scripts

going for a warm light-mode desk interface instead of dark glowing gradients (`firmware/screen_test.py`):

![ui light mode mockup](docs/01_ui_test_listening.png)

bring-up scripts ready for hardware arrival:
- `firmware/screen_test.py` - tkinter light mode ui states (idle / listening / speaking)
- `firmware/audio_test.py` - 150hz to 3.5khz speaker sweep + mic dbfs level check
- `firmware/camera_test.py` - pi camera module 3 continuous autofocus bench + auto-framing crop
- `firmware/radar_presence.py` - ld2410 uart parser (256k baud) for <85cm wake + 45s screen sleep
- `firmware/npu_bench.py` - yolov8s tensor prep and hailo-8 vs cpu pipeline check

## bill of materials

full itemized parts list with prices and store links is in [`bom.csv`](bom.csv). hardware notes and pinout maps live in [`hardware/parts.md`](hardware/parts.md) and [`hardware/wiring.md`](hardware/wiring.md).

## repo layout

```text
Orbit/
├── bom.csv                       # parts list and links
├── README.md
├── cad/
│   ├── chassis.py                # parametric cadquery enclosure (22 parts)
│   ├── drawings.py               # generates the a3 orthographic svg sheet
│   ├── README.md                 # cad bench notes and pre-print checks
│   ├── screen_frame.md           # bezel measurements and 65 deg tilt math
│   ├── acoustic_chamber.md       # speaker box volume and gasket specs
│   ├── orbit_front_bezel.blend   # earlier blender rough blockout
│   └── export/
│       ├── orbit-10-fit-assembly.step
│       ├── orbit-10-printable-assembly.step
│       ├── orbit-10-drawings.svg
│       ├── verification.json
│       └── parts/                # 22 .step and 22 .stl files ready to slice
├── docs/                         # diagrams, renders, and ui previews
├── firmware/
│   ├── screen_test.py
│   ├── audio_test.py
│   ├── audio_bench_notes.md
│   ├── camera_test.py
│   ├── radar_presence.py
│   └── npu_bench.py
└── hardware/
    ├── parts.md
    ├── wiring.md
    ├── display_setup.md
    └── thermal_power_notes.md
```
