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

audio:
- respeaker 6-mic circular array inside the removable raised pod on the top deck (needs foam isolation so speaker bass doesnt rattle the mics)
- adafruit uda1334a i2s stereo dac breakout so speaker playback keeps working even when the mic array is switched off
- tpa3116d2 stereo class-d amp board running straight off 20v
- 2x dayton audio dma45-4 1.5" 4-ohm drivers + 2x dma45-pr 1.5" passive radiators inside the sealed split ~300cc chamber

power and mounting notes:
running a stereo amp + pi 5 + 10.1" display off a standard 5v phone brick will immediately brown out the pi when bass hits. instead i'm using a ch224k usb-c pd decoy negotiating 20v from a 65w laptop gan charger. 20v goes straight to the amp with a 470uf buffer cap, and a pololu d24v50f5 (5v 5a synchronous buck) drops 20v down cleanly for the pi, screen, and sensors.

also mounted the bme680 on its own open sled down by the 4mm desk foot gap so it pulls cool room air before it passes over the pi heatsink.
