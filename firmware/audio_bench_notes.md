# audio setup and bench checklist

alsa device config and acoustic test plan for the respeaker array, onboard `UDA1334ATS` i2s dac (`orbit_carrier`), and tpa3116d2 amp once the printed box is ready.

## hardware chain
- microphone input: respeaker 6-mic circular array inside the removable top pod (usb audio input)
- speaker dac: `UDA1334ATS` ssop-16 stereo dac integrated on the custom carrier pcb (`J3` i2s pins 12, 35, 40 -> `J4` line out, keeps speaker playback working even when mic usb power is flipped off)
- amplifier: tpa3116d2 stereo board fed from the 20v pcb output (`J2`)
- speakers: 2x dayton dma45-4 1.5" 4-ohm drivers + 2x dma45-pr 1.5" passive radiators inside the split 340.4 mL (~300 mL net) chamber

## alsa mapping on pi os
once booted with `dtoverlay=hifiberry-dac` (or `i2s-mmap`) and usb mic connected, `aplay -l` and `arecord -l` should expose:
- capture: `hw:CARD=Array,DEV=0` (respeaker multi-channel 16-bit 16khz)
- playback: `hw:CARD=sndrpihifiberry,DEV=0` (i2s stereo out to the tpa3116d2 line input)

going to set `~/.asoundrc` to route default capture to downmixed ch1-2 for simple voice tests before playing with raw 6-channel beamforming.

## checks to run with `firmware/audio_test.py`
1. seal test (`--speaker`): run the 150hz to 3.5khz sine sweep through the printed `acoustic_sub_box` before mounting the pi. listen around 380hz and lower bass frequencies for gasket leaks or baffle buzz, and tweak the 2mm eva foam compression on the `1.2 x 1.6mm` sealing groove if needed.
2. ground hum check (`--mic`): measure idle room noise floor in dbfs and listen for switching whine when the pi cpu jumps under load. the carrier pcb ground planes + dedicated 3.3v ldo keep speaker returns off the analog dac and sensor lines.
3. rail sag check: scope the 20v line and `TPS54560BDDA` 5.1v output during bass peaks to make sure the 470uf buffer cap keeps `vcgencmd get_throttled` clean at `0x0`.
