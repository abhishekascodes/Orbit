# acoustic sub-enclosure notes

how i sized the internal speaker cartridge (`acoustic_sub_box` in `chassis.py`) so the speakers sit in their own sealed air space under the screen instead of echoing through the electronics cavity.

## why isolate the speaker box
if you mount 40mm drivers straight into a single open plastic case:
- passive radiators completely stop working because any gap around usb ports, cooling vents, or bezel seams bleeds air pressure.
- air pulses inside the chassis rattle the respeaker mic board on the top deck and stress ribbon cables.

## box geometry and volume math
- modeled as a split two-chamber box (`190mm` wide x `45.2mm` deep x `51.5mm` tall outer) with `3.2mm` walls and a `3.2mm` center divider wall so left and right channels don't fight each other.
- dry empty air volume measured directly from the solid model (`verification.json`): `170.19 mL` left + `170.19 mL` right = **`340.39 mL` total**.
- once two Dayton DMA45-4 driver baskets/magnets and rear DMA45-PR passive radiators sit inside the chambers, net working air volume drops right down to our **`~300 mL` target** (`150cc` per driver).
- front baffles (`speaker_baffle_left` and `speaker_baffle_right`) have `41.5mm` speaker cutouts and radial `2.8mm` slots covering both `48mm` and `50.2mm` Dayton DMA45-4 mounting bolt circles.
- rear face holds two `44.2mm` chamber openings paired with `passive_radiator_plate` clamps (`50.5mm` flange pocket) firing into the aft plenum.
- perimeter face has a continuous `1.2mm` deep x `1.6mm` wide gasket channel around both chambers for 2mm closed-cell eva foam tape, plus two `3mm` rear wire pass-through bores that need silicone/hot-glue sealing once speaker wires are pulled through.
