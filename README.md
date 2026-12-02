# orbit

hey, i'm abhishek. building my own open-source 10.1" desk assistant and smart display instead of buying an echo show or nest hub.

## why build this

normal smart displays are annoying to keep on a desk:
- they blast ads and random suggested feeds whenever you walk past them
- voice and camera streams go straight to cloud servers
- speaker sound is almost always an afterthought (tiny single driver in hollow plastic, rattling like a tin can)

what i'm building with orbit:
- runs local on a raspberry pi 5 + hailo-8 26 tops m.2 ai module on a dual m.2 hat with a 500gb nvme ssd
- physical dpdt toggle switch on the top deck kills power to the 6-mic array, plus a mechanical red sliding shutter over the camera lens (speaker playback stays working independently via the onboard i2s dac on my carrier pcb)
- actual split 340.4 mL (~300 mL working) acoustic box under the display with two 40mm dayton full-range drivers and passive radiators on a 20v class-d amp
- 65 degree tilted 10.1" ips touchscreen (1920x1200 rotated into desktop landscape), knurled aluminum volume dial on top, and 24ghz mmwave radar so the screen wakes up when i sit down and sleeps when i walk away

## custom power + i2s dac pcb (`hardware/pcb/`)

instead of wiring loose ch224k, buck converter, and i2s dac breakouts together with messy jumper wires inside the chassis, i designed a custom 2-layer carrier board in kicad (`94 x 58mm`, 0 erc errors, 0 drc errors):

![orbit carrier 3d pcb](docs/pcb_3d_top.png)

![orbit carrier schematic](docs/orbit_carrier.svg)

what is on the board (`hardware/pcb/orbit_carrier.kicad_sch`, `.kicad_pcb`, `gerbers.zip`):
- usb-c pd 20v trigger using a `CH224K` (cfg1 set with 6.8k resistor + 4a polyfuse `F1`)
- `TPS54560BDDA` 20v to 5.1v 5a synchronous buck regulator feeding the pi 5 header pins, display, and peripherals
- `470uF 35V` bulk buffer cap + keyed jst-xh output (`J2`) for the 20v class-d speaker amp
- isolated `AMS1117-3.3` ldo + `UDA1334ATS` i2s stereo audio dac (`J3` i2s in -> `J4` analog line out) so speaker audio keeps playing even when the privacy switch cuts mic power
- dual copper ground planes with stitching vias so high-current speaker returns stay out of the analog audio path

## cad and enclosure

modeled the full 22-part modular enclosure in cadquery (`cad/chassis.py`) so everything prints flat in petg or asa on a standard 256mm bed and screws together with m3 heat-set inserts. zero part clashes checked across all 30 printed pieces and 20 internal hardware keepouts (`cad/export/verification.json`).

![a3 cad drawing](cad/export/orbit-10-drawings.svg)

![3d printable stl parts](docs/cad_parts_overview.png)

main enclosure details (`cad/README.md` has the full print notes):
- outer bezel is 250 x 185 x 16mm tilted back at 65 degrees, total chassis depth is 134.4mm
- top deck holds a removable raised pod for the 70mm respeaker 6-mic board (clears the angled glass underneath), ec11 volume knob, and privacy slide switch
- split speaker cartridge (`cad/acoustic_chamber.md`) has 3.2mm walls, a 1.2mm deep eva foam gasket groove, and rear passive radiator clamp plates
- rear panel has 11 vertical exhaust vents above the pi cooler and bottom 4mm desk feet so cold intake air hits the bme680 sensor sled first

all `.step`, `.stl`, and full assembly step files (`orbit-10-fit-assembly.step` / `orbit-10-printable-assembly.step`) are in [`cad/export/`](cad/export).

## ui and firmware scripts

going for a warm light-mode desk interface instead of dark glowing gradients (`firmware/screen_test.py`):

![ui light mode mockup](docs/01_ui_test_listening.png)

bring-up scripts ready for hardware arrival:
- `firmware/screen_test.py` - tkinter light mode ui states (idle / listening / speaking)
- `firmware/controls_leds.py` - ec11 volume knob, privacy switch sense, amp mute, and sk6812 rgbw animations
- `firmware/orbit_core.py` - main state loop wiring radar wake/sleep, privacy override, and voice events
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
├── docs/                         # pcb renders, schematic svg, cad preview, ui mockups
├── firmware/
│   ├── orbit_core.py
│   ├── controls_leds.py
│   ├── screen_test.py
│   ├── audio_test.py
│   ├── audio_bench_notes.md
│   ├── camera_test.py
│   ├── radar_presence.py
│   └── npu_bench.py
└── hardware/
    ├── pcb/
    │   ├── orbit_carrier.kicad_pro
    │   ├── orbit_carrier.kicad_prl
    │   ├── orbit_carrier.kicad_sch
    │   ├── orbit_carrier.kicad_pcb
    │   └── gerbers.zip           # jlcpcb fabrication gerbers + drill files
    ├── parts.md
    ├── wiring.md
    ├── display_setup.md
    └── thermal_power_notes.md
```
