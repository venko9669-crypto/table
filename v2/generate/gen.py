import json,os,math
from math import *
from geo import solve,legs
from roll import wind
P=os.path.realpath('root/project')
E,DZ,AT,FT,Y=20.0,3.5,16,80,170
LT,LB=305,345   # pivot to top end, pivot to bottom end of the leg tube
a,zc,Rt,X=solve(E,Y,FT,DZ,400,LT,AT); G=legs(E,X,Y,zc,DZ)
f=lambda v:('%.4f'%v).rstrip('0').rstrip('.') if abs(v)>5e-5 else '0'
V=lambda p:'['+', '.join(f(c) for c in p)+']'
def w(n,t): open(f'{P}/{n}.txt','w').write('partdown 2\n'+t.strip()+'\n')
AL='material "6063-T5" (density: 2700 kg/m3, modulus: 69 GPa, yield: 145 MPa)\n  bought\n'
PR='material "PETG"\n  color "#e2703a"\n  made by print(walls: 4, infill: %d)\n  or made by print(process: "SLS"), material "PA12"\n'
BASE='  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'
w('slat.part',f'''part "Slat" {{
  {AL}  color "#cfd2d6"
  param len: length = 700 "Length"
  param od: length = 10 "Outside diameter"
  // rough: the tube's wall is a guess, so measure yours
  param wall: length = 1 "Tube wall"
  param pin_x: length = 0 "Locating holes from the middle, 0 for none"
  // The tube, as bought
  sketch ring on yz {{ tube = circle(d: od) - circle(d: od - 2 * wall) }}
  body = extrude(ring, len, both: true)
  // Two holes in the underside only, for the rails' pins
  sketch pins on xy {{ dots = repeat(circle(d: 4.4), at: [[-pin_x, 0], [pin_x, 0]]) + circle(d: 0.02, center: [0, 40]) }}
{BASE}}}''')
open(f'{P}/slat.part.txt','w').write(f'''partdown 2
part "Slat" {{
  {AL}  color "#cfd2d6"
  param len: length = 700 "Length"
  param od: length = 10 "Outside diameter"
  // rough: the tube's wall is a guess, so measure yours
  param wall: length = 1 "Tube wall"
  // The tube, as bought
  sketch ring on yz {{ tube = circle(d: od) - circle(d: od - 2 * wall) }}
  body = extrude(ring, len, both: true)
{BASE}}}
''')
open(f'{P}/slat_tie.part.txt','w').write(f'''partdown 2
part "Tie slat" {{
  {AL}  color "#cfd2d6"
  made by drill
  param len: length = 700 "Length"
  param od: length = 10 "Outside diameter"
  param wall: length = 1 "Tube wall"
  param pin_x: length = {f(X)} "Locating holes, from the middle"
  // The tube, as bought
  sketch ring on yz {{ tube = circle(d: od) - circle(d: od - 2 * wall) }}
  body = extrude(ring, len, both: true)
  // why: drilled sideways through the middle of its height, where bending barely stresses the tube
  sketch pins on xz {{
    near_hole = circle(d: 4, center: [pin_x, 0])
    far_hole = circle(d: 4, center: [-pin_x, 0])
  }}
  locating_holes = cut(pins)
{BASE}}}
'''.replace('  bought\n','',1))
open(f'{P}/rail.part.txt','w').write(f'''partdown 2
part "Rail" {{
  {AL.replace("  bought"+chr(10),"")}  color "#8b929b"
  made by saw then drill
  param len: length = 516 "Length"
  param od: length = 10 "Outside diameter"
  param wall: length = 1 "Tube wall"
  // Cut from one of the spare slat tubes
  sketch ring on xz {{ tube = circle(d: od) - circle(d: od - 2 * wall) }}
  body = extrude(ring, len, both: true)
  // why: sideways through the middle of its height, where bending barely stresses the tube
  sketch pins on yz {{
    near_hole = circle(d: 4, center: [190, 0])
    far_hole = circle(d: 4, center: [-190, 0])
  }}
  pin_holes = cut(pins)
{BASE}}}
''')
w('pin.part',f'''part "Locating pin" {{
  material "304 stainless"
  bought
  color "#9aa0a6"
  designation "ISO 2338 4 x 18"
  // Glued through a tie slat, standing 4 out on each side
  sketch disc on xz(-9) {{ outline = circle(d: 4) }}
  pin = extrude(disc, 18)
  tips = chamfer(edges(pin.start + pin.end), 0.5)
{BASE}}}''')
w('lock_pin.part',f'''part "Clip pin" {{
  material "304 stainless"
  bought
  color "#9aa0a6"
  designation "ISO 2338 4 x 14"
  // Runs through a tie clip and the rail
  sketch disc on yz(-7) {{ outline = circle(d: 4) }}
  pin = extrude(disc, 14)
{BASE}}}''')
w('leg.part',f'''part "Leg" {{
  material "6063-T5" (density: 2700 kg/m3, modulus: 69 GPa, yield: 145 MPa)
  color "#6f7780"
  made by drill
  param len: length = 650 "Length"
  param od: length = 15 "Outside diameter"
  // rough: the tube's wall is a guess, so measure yours
  param wall: length = 1.5 "Tube wall"
  // The thick tube, uncut
  param up: length = {LT} "Pivot to the top end"
  sketch ring on xy(up - len) {{ tube = circle(d: od) - circle(d: od - 2 * wall) }}
  body = extrude(ring, len)
  // why: above the middle, so the feet stand wider than the rails and the table is harder to tip
  sketch pivot on xz {{ dot = circle(d: 5.2) }}
  pivot_hole = cut(pivot)
{BASE}}}''')
# ---- link
w('link.part',f'''part "Chain link" {{
  {PR%40}
  param pitch: length = 20 "Slat to slat"
  param slat_d: length = 10 "Slat diameter"
  param wall: length = 2 "Wall around a slat"
  param ply: length = 6 "Width of each eye"
  param play: length = 0.4 "Gap between eyes"
  let lobe = slat_d + 2 * wall
  let flush = slat_d / 2 - 0.4

  // The inner eye turns freely on its slat. Its flat top sits just under the slats' tops
  sketch inner_plan on yz {{
    inner_shape = (circle(d: lobe) + rect(pitch - lobe / 2 - 0.5, flush + 4.4, center: [(pitch - lobe / 2 - 0.5) / 2, (flush - 4.4) / 2])) & rect(60, 20, center: [0, flush - 10])
  }}
  inner_eye = extrude(inner_plan, ply)
  // The outer eye grips the next slat and closes over its cut end
  sketch outer_plan on yz(ply + play) {{
    outer_shape = (circle(d: lobe, center: [pitch, 0]) + rect(pitch - lobe / 2 - 0.5, flush + 4.4, center: [pitch - (pitch - lobe / 2 - 0.5) / 2, (flush - 4.4) / 2])) & rect(90, 20, center: [0, flush - 10])
  }}
  outer_eye = extrude(outer_plan, ply + 1.6)
  // Joins the two eyes, clear of the neighbors on both sides
  sketch waist_plan on yz {{
    waist_shape = rect(pitch - lobe - 1, flush + 4.4, center: [pitch / 2, (flush - 4.4) / 2])
  }}
  waist = extrude(waist_plan, 2 * ply + play + 1.6)
  // Running fit
  sketch free_plan on yz(-1) {{ free = circle(d: slat_d + 0.5) }}
  free_bore = extrude(free_plan, 0.01)
{BASE}}}''')
open(f'{P}/link.part.txt','w').write(f'''partdown 2
part "Chain link" {{
  {PR%90}
  param pitch: length = 20 "Slat to slat"
  param slat_d: length = 10 "Slat diameter"
  param wall: length = 2 "Wall around a slat"
  param ply: length = 6 "Width of each eye"
  param play: length = 0.4 "Gap between eyes"
  param grip: length = 0.1 "Squeeze on the slat"
  let lobe = slat_d + 2 * wall
  let flush = slat_d / 2 - 0.4
  let arm = pitch - lobe / 2 - 0.5
  let low = lobe / 2 - 2.4

  // The inner eye turns freely on its slat. Its flat top sits just under the slats' tops
  sketch inner_plan on yz {{
    ring_a = circle(d: lobe)
    arm_a = rect(arm, flush + low, center: [arm / 2, (flush - low) / 2])
    under_a = rect(80, 20, center: [0, flush - 10])
    inner_raw = (ring_a + arm_a) & under_a
    inner_shape = round(inner_raw, 1.2)
  }}
  inner_eye = extrude(inner_plan, ply)
  // The outer eye grips the next slat and closes over its cut end
  sketch outer_plan on yz(ply + play) {{
    ring_b = circle(d: lobe, center: [pitch, 0])
    arm_b = rect(arm, flush + low, center: [pitch - arm / 2, (flush - low) / 2])
    under_b = rect(90, 20, center: [0, flush - 10])
    outer_raw = (ring_b + arm_b) & under_b
    outer_shape = round(outer_raw, 1.2)
  }}
  outer_eye = extrude(outer_plan, ply + 1.6)
  // Joins the two eyes, clear of the neighbors on both sides
  sketch waist_plan on yz {{
    waist_shape = rect(pitch - lobe - 1, flush + low, center: [pitch / 2, (flush - low) / 2])
  }}
  waist = extrude(waist_plan, 2 * ply + play + 1.6)
  // Running fit: the inner eye must turn when the top rolls
  sketch free_plan on yz(ply + 1) {{
    turning = circle(d: slat_d + 0.5)
    blunt_a = rect(7.2, 6, center: [0, flush])
    free = turning + blunt_a
  }}
  free_bore = cut(free_plan, depth: ply + 2)
  // The open slit at the top lets this eye spring, so it grips on any printer
  sketch grip_plan on yz(2 * ply + play) {{
    tight = circle(d: slat_d - grip, center: [pitch, 0])
    blunt_b = rect(7.2, 6, center: [pitch, flush])
    held = tight + blunt_b
  }}
  grip_bore = cut(grip_plan, depth: ply + play / 2)
  frame print_bed = place(origin: [7, 10, flush], z: [0, 0, 1])
{BASE}}}
''')
w('end_cap.part',f'''part "End cap" {{
  {PR%40}
  param slat_d: length = 10 "Slat diameter"
  param grip: length = 0.1 "Squeeze on the slat"
  let flush = slat_d / 2 - 0.4
  // Closes the one slat end that no link reaches
  sketch plan on yz(6.4) {{
    ring_a = circle(d: slat_d + 4)
    under_a = rect(40, 20, center: [0, flush - 10])
    shape = ring_a & under_a
  }}
  cap = extrude(plan, 7.6)
  sketch grip_plan on yz(12.4) {{
    tight = circle(d: slat_d - grip)
    blunt_b = rect(7.2, 6, center: [0, flush])
    held = tight + blunt_b
  }}
  grip_bore = cut(grip_plan, depth: 8)
  frame print_bed = place(origin: [14, 0, 0], z: [1, 0, 0])
{BASE}}}''')
w('clip.part',f'''part "Top clip" {{
  {PR%40}
  param rail_d: length = 10 "Rail diameter"
  param lip: length = 9.2 "Mouth that the slat snaps through"
  // Glued over the rail's end, it grips the outermost slat
  sketch plan on xy(-8) {{ outline = rect(14, 20, corner: 3) }}
  block = extrude(plan, 21.5)
  // why: the closed end covers the rail's cut edge, right under the last slat
  sketch rail_plan on xz(10) {{ rail_shape = circle(d: rail_d + 0.3) }}
  rail_bore = cut(rail_plan, depth: 18)
  // The slat rests on the rail itself, 10 above the rail's axis
  sketch slat_plan on yz {{
    bed = circle(d: rail_d + 0.2, center: [0, rail_d])
    mouth = rect(lip, 10, center: [0, rail_d + 5])
    lead = polygon([[-lip / 2, rail_d + 2.2], [lip / 2, rail_d + 2.2], [lip / 2 + 3, rail_d + 5.2], [-lip / 2 - 3, rail_d + 5.2]])
    slat_shape = bed + mouth + lead
  }}
  slat_seat = cut(slat_plan)
  foot_edge = chamfer(edges(block.bottom, block.sides), 0.6)
  frame print_bed = place(block.bottom, at: [0, 0])
{BASE}}}''')
w('tie_clip.part',f'''part "Tie clip" {{
  {PR%60}
  param rail_d: length = 10 "Rail diameter"
  param lip: length = 9.2 "Mouth that the slat snaps through"
  param pin_d: length = 4 "Pin through the slat"
  // Pinned and glued to the rail right beside a leg seat, so the leg can't spread along the rail
  sketch plan on xy(-8) {{ outline = rect(14, 20, corner: 3) }}
  block = extrude(plan, 21.5)
  sketch rail_plan on xz {{ rail_shape = circle(d: rail_d + 0.3) }}
  rail_bore = cut(rail_plan)
  sketch slat_plan on yz {{
    bed = circle(d: rail_d + 0.2, center: [0, rail_d])
    mouth = rect(lip, 10, center: [0, rail_d + 5])
    lead = polygon([[-lip / 2, rail_d + 2.2], [lip / 2, rail_d + 2.2], [lip / 2 + 3, rail_d + 5.2], [-lip / 2 - 3, rail_d + 5.2]])
    slat_shape = bed + mouth + lead
  }}
  slat_seat = cut(slat_plan)
  // The slat's pin drops in here, which ties the two rails together
  sketch pin_plan on xz {{
    pin_bed = circle(d: pin_d + 0.4, center: [0, rail_d])
    pin_way = rect(pin_d + 0.4, 10, center: [0, rail_d + 5])
    pin_slot = pin_bed + pin_way
  }}
  pin_notch = cut(pin_plan)
  // A steel pin locks this clip to the rail, so the leg joint doesn't rely on glue
  sketch lock_plan on yz {{ lock = circle(d: 4) }}
  lock_hole = cut(lock_plan)
  foot_edge = chamfer(edges(block.bottom, block.sides), 0.6)
  frame print_bed = place(block.bottom, at: [0, 0])
{BASE}}}''')
def leg_dir(g): return [-c for c in g['v']]
for nm,g,lab in(('corner_a',G[0],'A'),('corner_b',G[1],'B')):
    d=leg_dir(g); at=g['lt']-LT
    w(f'{nm}.part',f'''part "Rail seat {lab}" {{
  {PR%100}
  param leg_d: length = 15 "Leg diameter"
  param rail_d: length = 10 "Rail diameter"
  param wall: length = 2.2 "Wall around the leg"
  param mouth: length = 9.2 "Mouth that the rail snaps through"
  param stop: length = {f(at)} "Leg end to rail axis"
  param grip_len: length = 32 "Depth of the leg socket"
  // why: the leg's axis passes through the rail's axis, so load never twists the rail
  frame leg_line = place(origin: [0, 0, 0], z: {V(d)}, x: [0, 1, 0])

  // The cradle that the rail drops into
  sketch cradle_plan on xz {{ round_back = circle(d: rail_d + 7) }}
  cradle = extrude(cradle_plan, 19.4, both: true)
  // The socket that stays on the leg
  sketch socket_plan on leg_line {{ outside = circle(d: leg_d + 0.3 + 2 * wall) }}
  socket = extrude(socket_plan, stop + grip_len)
  // Open the cradle upward
  open_top = cut(above: xy(2.6))
  sketch rail_plan on xz {{
    rail_shape = circle(d: rail_d + 0.3)
    entry = rect(mouth, 20, center: [0, 10])
    rail_way = rail_shape + entry
  }}
  rail_seat = cut(rail_plan)
  frame leg_mouth = place(origin: {V([c*(at+32) for c in d])}, z: {V(d)}, x: [0, 1, 0])
  sketch bore_plan on leg_mouth {{ inside = circle(d: leg_d + 0.3) }}
  leg_bore = cut(bore_plan, depth: grip_len)
  frame print_bed = place(origin: [0, 0, 2.6], z: [0, 0, 1])
{BASE}}}''')
for nm,g,lab in(('foot_a',G[0],'A'),('foot_b',G[1],'B')):
    v=g['v']; d=leg_dir(g); ex=g['lf']-LB
    w(f'{nm}.part',f'''part "Foot {lab}" {{
  {PR%100}
  param leg_d: length = 15 "Leg diameter"
  param wall: length = 2.2 "Wall around the leg"
  param reach: length = {f(ex)} "Leg end to floor, along the leg"
  param grip_len: length = 28 "Depth of the leg socket"
  // Runs on along the leg's own line, so it folds into the bundle and still widens the stance
  frame leg_line = place(origin: {V([c*8 for c in d])}, z: {V(v)}, x: [0, 1, 0])
  sketch body_plan on leg_line {{ outside = circle(d: leg_d + 0.3 + 2 * wall) }}
  body = extrude(body_plan, reach + grip_len + 8)
  // A flat sole that lies on the floor
  sole = cut(below: xy)
  frame leg_mouth = place(origin: {V([c*(ex+28) for c in v])}, z: {V(v)}, x: [0, 1, 0])
  sketch bore_plan on leg_mouth {{ inside = circle(d: leg_d + 0.3) }}
  leg_bore = cut(bore_plan, depth: grip_len)
  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, -1])
{BASE}}}''')
# hub: a four-sided block; each leg swings flat against one side
ns=[g['n'] for g in G]; ap=E-7.5-0.3
def cross(n1,n2):
    det=n1[0]*n2[1]-n1[1]*n2[0]; return ((ap*n2[1]-ap*n1[1])/det,(ap*n1[0]-ap*n2[0])/det)
pts=[cross(ns[i],ns[(i+1)%4]) for i in range(4)]
w('hub.part',f'''part "Hub" {{
  {PR%100}
  param tall: length = 34 "Height"
  param half_tall: length = 17 "Middle to top"
  param bolt_d: length = 5.2 "Bolt holes"
  param step: length = {DZ} "Each bolt off the middle, so the two cross"
  // Each leg swings flat against its own side of this block
  sketch plan on xy(-half_tall) {{
    sides = polygon([{', '.join(V(p) for p in pts)}])
    trim = rect(25, 60, corner: 4, turn: {f(degrees(atan2((pts[0][1]+0),(pts[0][0]))) if False else 0)} deg)
    outline = sides & trim
  }}
  block = extrude(plan, tall)
  rims = chamfer(edges(block.top + block.bottom, block.sides), 1)
  // Two long bolts, one above the other
  frame bolt_a = place(origin: {V([ns[0][0]*40,ns[0][1]*40,DZ])}, z: {V([ns[0][0],ns[0][1],0])})
  frame bolt_b = place(origin: {V([ns[1][0]*40,ns[1][1]*40,-DZ])}, z: {V([ns[1][0],ns[1][1],0])})
  hole_a = hole(bolt_a, at: [0, 0], d: bolt_d, depth: 90)
  hole_b = hole(bolt_b, at: [0, 0], d: bolt_d, depth: 90)
  frame print_bed = place(block.bottom, at: [0, 0])
{BASE}}}''')
w('bolt.part',f'''part "Pivot bolt" {{
  material "Stainless A2-70" (density: 8000 kg/m3, modulus: 193 GPa, yield: 450 MPa)
  bought
  color "#9aa0a6"
  designation "ISO 7380 M5 x 60 A2-70"
  param grip: length = {2*(E+7.5)} "Between head and nut"
  // The bolt's middle is at the origin
  sketch shank_plan on xy({-(E+7.5)-5}) {{ shank_shape = circle(d: 5) }}
  shank = extrude(shank_plan, {2*(E+7.5)+5+1})
  sketch head_plan on xy({E+7.5}) {{ head_shape = circle(d: 9.5) }}
  head = extrude(head_plan, 2.75)
  head_round = fillet(edges(head.top), 1.6)
{BASE}}}''')
w('nut.part',f'''part "Lock nut" {{
  material "304 stainless"
  bought
  color "#9aa0a6"
  designation "ISO 10511 M5"
  sketch plan on xy {{ outline = ngon(6, across: 8) - circle(d: 5) }}
  nut = extrude(plan, 5)
{BASE}}}''')
json.dump(dict(X=X,zc=zc),open('dims.json','w'))
if __name__=="__main__": print('X',X,'zc',zc,[ (round(g['lt']-325,2),round(g['lf']-325,2),round(degrees(g['al']),2)) for g in G][:2])
