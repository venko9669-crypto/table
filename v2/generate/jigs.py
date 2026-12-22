# Drill guides: the pipe lies in a bore and the bit runs in a vertical hole that meets the bore's centre line.
import sys
D=sys.argv[1]
PR='material "PETG"\n  color "#3f7fae"\n  made by print(walls: 4, infill: 20)\n'
def pipe(fn,title,tube,bit,guide,label):
    axis=tube/2+0.4/2+5            # floor under the pipe is 5 mm
    top=axis+tube/2+guide; w=tube+0.4+12; fl=w+28
    open(f'{D}/{fn}.part.txt','w').write(f'''partdown 2
part "{title}" {{
  {PR}
  param tube_d: length = {tube} "Pipe diameter"
  param bit_d: length = {bit} "Drill bit"
  param fit: length = 0.4 "Room around the pipe"
  let axis_up = tube_d / 2 + fit / 2 + 5
  let tall = axis_up + tube_d / 2 + {guide}
  let wide = tube_d + fit + 12

  // Wide, flat foot: it keeps the bit upright and screws or clamps to a board
  sketch foot_plan on xy {{ foot_shape = rect(40, wide + 28, corner: 5) }}
  foot = extrude(foot_plan, 5)
  // Ends are 20 mm from the hole on both sides, for measuring
  sketch body_plan on xy {{ body_shape = rect(40, wide, corner: 2) }}
  body = extrude(body_plan, tall)
  sketch bore_plan on yz {{ bore_shape = circle(d: tube_d + fit, center: [0, axis_up]) }}
  bore = cut(bore_plan)
  // Guides the bit through the exact middle of the pipe
  sketch bit_plan on xy {{ bit_shape = circle(d: bit_d + 0.3) }}
  bit_guide = cut(bit_plan)
  bit_mouth = chamfer(edges(bit_guide.walls, body.top), 1)
  // Marks the hole's position from the sides
  sketch notch_plan on yz(0) {{ mark = polygon([[wide / 2 - 0.8, tall - 12], [wide / 2 + 1, tall - 12], [wide / 2 + 1, 5], [wide / 2 - 0.8, 5]]) + polygon([[-wide / 2 + 0.8, tall - 12], [-wide / 2 - 1, tall - 12], [-wide / 2 - 1, 5], [-wide / 2 + 0.8, 5]]) }}
  side_marks = cut(notch_plan, depth: 0.8, both: true)
  screw_holes = hole(foot.top, at: [[-12, wide / 2 + 7.5], [12, wide / 2 + 7.5], [-12, -wide / 2 - 7.5], [12, -wide / 2 - 7.5]], d: 4.5)
  sketch words on body.front {{ label = text("{label}", height: 5, font: bold, at: [0, tall - 9], align: center) }}
  lettering = cut(words, depth: 0.6)
  frame print_bed = place(foot.bottom, at: [0, 0])
  frame base = place(origin: [0, 0, axis_up], z: [0, 0, 1], x: [1, 0, 0])
}}
''')
pipe('leg_guide','Leg drill guide',15,5.2,22,'LEG 5.2')
pipe('slat_guide','Slat drill guide',10,4,20,'SLAT 4')
# caps the notched clip lying on its side: clip is 14 (up) x 20 (along the rail) x 21.5, rail 8 from its base face
open(f'{D}/clip_guide.part.txt','w').write(f'''partdown 2
part "Clip drill guide" {{
  {PR}
  param bit_d: length = 4 "Drill bit"
  param fit: length = 0.4 "Room around the clip"
  // Drawn with x along the drill, as the clip is on the rail
  sketch outside on yz(-3) {{ shape = rect(32, 21.5 + fit + 8, center: [0, 2.75], corner: 3) }}
  body = extrude(outside, 30)
  sketch pocket_plan on yz(7.2) {{ pocket_shape = rect(20 + fit, 21.5 + fit, center: [0, 2.75]) }}
  pocket = cut(pocket_plan, depth: 20)
  // The rail lies off center, so the guide only fits the right way round
  sketch rail_plan on yz(5.3) {{ rail_way = rect(60, 10.6) }}
  rail_slot = cut(rail_plan, depth: 20)
  sketch bit_plan on yz(-10) {{ bit_shape = circle(d: bit_d + 0.3) }}
  bit_guide = cut(bit_plan)
  frame print_bed = place(origin: [27, 0, 0], z: [1, 0, 0])
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
''')
