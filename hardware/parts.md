# parts list

main compute:
- raspberry pi 5 (8gb or 16gb) + official active cooler
- waveshare pcie to 2-ch m.2 hat+ (b) so both a 2280 ssd and a 2242 ai card sit on the same board
- crucial p3 plus 500gb nvme ssd (m.2 2280)
- waveshare hailo-8 m.2 key m module (26 tops) for local vision, wake word, and gesture tracking

display, camera, and sensors:
- waveshare 10.1" dsi lcd (e) 1920x1200 ips touch panel (using dsi ribbon instead of chunky hdmi plugs inside the wedge)
- pi camera module 3 wide
- hi-link ld2410 24ghz mmwave presence sensor over uart to wake the screen when i sit down
- bme680 breakout for desk temp, humidity, and voc
- ec11 rotary encoder with a 26mm knurled aluminum knob on the top deck
- sk6812 rgbw led strip (went with rgbw over plain rgb so warm white alerts look nice)
- dpdt slide switch on top + physical sliding shutter on the bezel to kill mic/cam hardware completely

custom carrier pcb + audio (`hardware/pcb/`):
- custom 2-layer kicad board (`orbit_carrier.kicad_pcb`) combining usb-c pd 20v trigger (`CH224K`), 5.1v 5a buck (`TPS54560BDDA`), 3.3v ldo (`AMS1117-3.3`), `UDA1334ATS` i2s stereo dac, 470uf 35v bulk filter cap, and jst-xh harness headers
- respeaker 6-mic circular array inside the removable raised pod on the top deck (needs foam isolation so speaker bass doesnt rattle the mics)
- tpa3116d2 stereo class-d amp board running straight off the 20v pcb output (`J2`) and line-out (`J4`)
- 2x dayton audio dma45-4 1.5" 4-ohm drivers + 2x dma45-pr 1.5" passive radiators inside the sealed split ~300cc chamber

power and mounting notes:
running a stereo amp + pi 5 + 10.1" display off a standard 5v phone brick will immediately brown out the pi when bass hits. plugging a 65w laptop gan charger into `J1` on the carrier pcb negotiates 20v via `CH224K`, sends 20v straight to the amp with the 470uf cap smoothing bass spikes, and steps down to 5.1v 5a cleanly through `TPS54560BDDA`.

also mounted the bme680 on its own open sled down by the 4mm desk foot gap so it pulls cool room air before it passes over the pi heatsink.
