# screen bezel and tilt notes

notes from laying out the 10.1" display pocket, m3 inserts, and 65 degree tilt angle in `chassis.py`.

## display pocket and glass check
- front bezel outer footprint is `250.0 x 185.0 x 16.0mm`, angled back at 65 degrees with the bottom bezel lip `63mm` above the shell floor (+ 4mm desk feet = `67mm` off the desk).
- current cutout pocket in `front_bezel` is `230.0 x 145.0 x 7.5mm` deep, sized around a `228 x 143 x 6.5mm` glass envelope with 1.0mm clearance per side for petg shrinkage and thermal expansion.
- glass loads in from the rear and gets clamped by 4 printed `screen_retaining_tab` clips using m3 screws into `4.6mm x 5.7mm` brass heat-set insert bosses.
- centred a `22mm` wide back flex channel (`50 x 4.3mm` clearance trough) below the screen so the dsi ribbon drops behind the bezel without getting pinched against the speaker box.
- thing to double check before printing: waveshare lists `239 x 147mm` overall PCB/bezel dimensions on their 10.1" dsi lcd (e) spec sheet (`216.6 x 135.4mm` active display area). once the display physically arrives, i'll measure the glass vs pcb overhang with calipers and update `front_bezel()` in `chassis.py` before running the full 250mm print.

## camera and shutter cutout
- centered `9mm` lens aperture (`r=4.5mm`) sits near the top of the bezel at `u=174.4mm`.
- rear pocket fits the Pi Camera Module 3 Wide pcb (`25 x 24mm`) mounted on a slotted `camera_carrier` bracket so i can center the lens cleanly.
- cut two `1.6mm` shallow grooves above and below the aperture on the front face to hold `camera_shutter_track` and a red `camera_shutter_slider` so the lens can be physically blocked even independently of the top power switch.

## why 65 degrees
mocked up 60, 65, and 75 degree angles on the desk:
- 75 deg felt like staring into a vertical wall and caught overhead room light glare.
- 60 deg pushed the back of the enclosure past 150mm deep.
- 65 deg hits eye line comfortably at ~50cm sitting distance and keeps total chassis depth at `134.4mm` (132mm shell + slight rear overhang of the mic pod).
