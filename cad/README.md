# orbit cad files

split up the whole enclosure in cadquery (`chassis.py` + `drawings.py`) so every piece prints cleanly in petg/asa on a standard 256mm bed and screws together with m3 brass heat-set inserts. all dimensions are in mm.

what is in here:
- `export/orbit-10-printable-assembly.step` - all 30 printed instances sitting in their assembled spots
- `export/orbit-10-fit-assembly.step` - same assembly plus 20 `REF_` keepout blocks for the pi 5, m.2 hat, cooler, amp, buck, speakers, and sensors
- `export/parts/` - 22 individual part designs exported as both `.step` and `.stl` (already oriented flat on the print bed)
- `export/orbit-10-drawings.svg` - a3 orthographic drawing sheet with front, side, top, and cross-section views
- `export/verification.json` - bounding boxes, volumes, and interference check results (0 collisions across parts and hardware keepouts)
- `orbit_front_bezel.blend` - earlier blender blockout i used while figuring out proportions before moving to parametric cadquery

design notes & tolerances:
- the front glass still sits at 65 degrees (`LIP_Z = 63mm`, plus 4mm desk feet underneath so cold intake air actually gets to the bme680 sensor). total depth from front bezel lip to the rear mic pod edge is 134.4mm (`REAR_Y = 132mm` for the shell back).
- kept the main top deck at `246 x 38 x 4mm` and put the 70mm respeaker board inside a removable raised mic pod on top so it clears the angled screen glass behind the bezel. the 6 mic grille ports sit on a 52mm circle.
- front bezel is `250 x 185 x 16mm` with a `230 x 145mm` pocket (7.5mm deep) and 4 rear m3 retaining tabs. note to self: waveshare's datasheet for the 10.1" dsi lcd (c)/(e) lists a `239 x 147mm` overall board/bezel outline while active area is `216.6 x 135.4mm`, so once the panel lands on my desk i need to check the real glass outline and dsi flex exit with calipers and tweak the pocket params in `chassis.py` if needed before printing the big bezel.
- split speaker cartridge has two isolated cavities totaling `340.4 mL` empty (`170.2 mL` per side), which lands right around my `300 mL` working target once the dma45-4 driver baskets and rear radiators eat up volume. walls are 3.2mm thick with a `1.2mm` deep x `1.6mm` wide channel for closed-cell eva foam gaskets.
- rear panel has 11 vertical exhaust slots (`4 x 14mm` on 16mm centers) lined up above the pi 5 cooler, `58 x 49mm` m2.5 pi mounting bosses, and a `14 x 7mm` usb-c cutout at the bottom. amp and buck sit on removable strap-fit sleds so i can swap boards without reprinting the entire rear cover.

print plan once hardware shows up:
1. test print one `speaker_baffle_left`, one `screen_retaining_tab`, and the `microphone_pod` first to check m3 insert bore fits (`4.6mm` pilot) and speaker/mic hole alignment.
2. dry-fit the camera carrier, shutter track, red sliding shutter, and top deck slide switch.
3. seal and sweep-test the speaker cartridge around 380hz before installing the pi so any foam gasket leaks get caught early.
4. print `front_bezel` face-down/flat, `rear_shell` bottom-down, and turn off automatic brim on the 250mm bezel if slicing on a 256mm plate (use small corner mouse-ears instead).
