# orbit

wanted to make my own desk display / offline alexa instead of buying an echo show that just sits there throwing ads and sending audio to amazon.

since its just a pi 5 (8gb + 128gb nvme) with a 10.1" screen, wide cam, 24ghz radar and esp32-c6, it wont just do basic voice timers. plan is to run whisper and piper locally on the pi, wake the screen up with the radar when i sit down so it shows timers/room temp/power draw, use the camera behind the sliding cover for local vision stuff, and run wifi6/thread smart home control on the esp32. also put two 3 inch speakers in a sealed petg box at the bottom so music and speech actually sound normal instead of buzzing through a tiny module, and wired a real switch on top to cut 3.3v power straight off the mics.

![schematic](docs/schematic.svg)

## pcb & cad

moved away from just wiring loose breakout boards together onto a 4 layer carrier pcb in kicad ([pcb/carrier.kicad_pcb](pcb/carrier.kicad_pcb), gerbers in [pcb/gerbers.zip](pcb/gerbers.zip)). pi 5 gets its own 27w usbc psu while the amp, screen and sensors run on a separate 5v 5a barrel jack with a fuse, tvs and ina226 so speaker peaks dont crash the pi. audio goes over i2s into uda1334ts + pam8403, a pico rp2040 handles the 4 top inmp441 mics, ap63203 supplies 3.3v for the esp32-c6/radar/sensors, and sht40 sits down by the intake vent away from pi heat.

cad is sized to print in petg on a 256mm bed: freecad source in [cad/orbit.FCStd](cad/orbit.FCStd), full assembly in [cad/assembly.step](cad/assembly.step), and all 16 step/stl parts inside [cad/parts](cad/parts). bom with all 37 parts and indian store links is in [bom.csv](bom.csv) (Rs 50,088.80 / $540.17).

![printed parts](docs/parts.png)

## status

right now its all cad + kicad + gerbers + bom ready to order, nothing soldered or powered on yet. once parts and boards show up i still need to print the enclosure and check fitment (especially the 10.1" screen pocket, nvme clearance and sealing the speaker box), test the 3.3v buck and 5v rail under real speaker + wifi load, and write/flash the pico 4-mic i2s firmware, radar wake and local pi voice software.
