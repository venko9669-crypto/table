# Roll-up table, version 2

A redesign that uses the same tubes as version 1, but rolls up much smaller.
The live 3D model is in a private Claude 3D Build.

| | Version 1 | Version 2 |
|---|---|---|
| Rolled up | about 230 mm across x 704 mm | 104 x 108 x 734 mm |
| Loose pieces when packed | 4 legs, hub, 4 feet, 4 mounts, 2 lock tubes | folded legs, 2 rails |
| Printed plastic | about 880 g PETG | about 220 g PETG |

Open size: 700 x 500 mm slats (about 703 x 514 mm overall), 415 mm high.

## How it works

- **Legs** stay joined to a small hub by two M5 bolts and fold parallel, like a camp stool.
- **Two rails** snap into seats on the legs and run under all 26 slats, so the chain takes no load.
- **End clips** close the rail ends and hold the first and last slats.
- **One printed link**, used 50 times, joins the slats and closes over their ends.
- **Tie clips**, glued to the rails beside each leg seat, catch steel pins through slats 4 and 23.
  Together they keep the legs from spreading. The rails themselves need no holes.
- The top rolls around the folded legs, with the rails between them.

## Parts

Tubes: 26 slats 10 x 700 (two drilled sideways), 2 rails 10 x 516 cut from spares, 4 legs 15 x 650.
Bought: 2 bolts M5 x 60, 2 lock nuts M5, 4 steel pins 4 x 18, epoxy, a strap.
Printed: 50 links, 2 end caps, 4 end clips, 4 tie clips, 4 rail seats (2 A, 2 B), 4 feet (2 A, 2 B), 1 hub.

`print/` has two plates for a 220 x 220 mm bed, no supports needed.
`partdown/` is the source of the model, and `generate/` the scripts that compute the
leg geometry, the winding of the roll and the assembly.

## Estimates (not tested on a real table)

Assumes aluminum 6063-T5, 1 mm walls on the thin tubes and 1.5 mm on the legs.

- 10 kg spread over the top: safety factor 2.65 in the legs, 3.4 in the rail seats.
- The end slat, 4 kg over one rail: safety factor 2.04 in the rail.
- Middle joint at 10 kg: safety factor 3.6 in the printed hub (4.9 if printed solid), 3.8 in the M5 bolts (stainless A2-70).
  On uneven ground, when only two opposite legs carry, halve these and the leg figure.
- One slat alone: 4 kg in the middle, safety factor 1.64.
- The empty table starts to tip at about 5.5 to 6 kg pressed on a short edge.

Print one link and one clip first, and try them on a real tube.
