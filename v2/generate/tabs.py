import json
from gen import G
P='root/project/'
d=lambda n,o:open(P+n,'w').write(json.dumps(o,ensure_ascii=False))
d('try_it.tab.txt',{"title":"Try it","about":"Set it for breakfast, then push on it","show":"world","format":"2.118","physics":6,"result":"simulated","place":"campsite",
"camera":{"from":[28,12],"at":[0,0,260],"span":1150},
"props":{"kettle":{"model":"kettle","grams":"1.8 kg","at":[-130,60,416]},"plate":{"model":"plate","at":[70,-60,416]},"apple":{"model":"apple","at":[70,-60,440]},"mug":{"model":"mug","grams":"600 g","at":[230,110,416]},"book":{"model":"book","at":[-180,-130,416]}},
"scenes":[
{"title":"Breakfast outside","seconds":5,"steps":[{"t":0.6,"for":1.6,"carry":"mug","to":[260,-120,418],"button":"Move the mug"},{"t":3,"for":1.2,"push":["design",0,0,415],"force":[0,0,"-10 kg"],"button":"Lean on the middle"}]},
{"title":"Push the edge","seconds":5,"props":{"kettle":None,"plate":None,"apple":None,"mug":None,"book":None},
 "sliders":[{"name":"Push","id":"p","range":["1 kg","9 kg"],"value":"3 kg","step":"0.5 kg","shownAs":"mass (kg)"}],
 "readouts":[{"name":"Tilt","tilt":"design"}],
 "steps":[{"t":0.6,"for":1.5,"push":["design",0,-250,415],"force":[0,0,"-p * newtons_per_gram"],"button":"Push the long edge"},{"t":3,"for":1.5,"push":["design",355,0,415],"force":[0,0,"-p * newtons_per_gram"],"button":"Push the short edge"}]}]})
MV=[]
for i,g in enumerate(G):
    t='ab'[i%2]; k=i//2; v=[round(c,3) for c in g['v']]
    MV+=[{'add':f'feet_{t}[{k}]','on':f'legs[{i}]','from':[-c for c in v],'glue':True},{'add':f'seats_{t}[{k}]','on':f'legs[{i}]','from':v,'glue':True}]
S=[]
def st(t,n=None,m=None,**k): 
    o={"title":t}; 
    if n:o["note"]=n
    if m:o["moves"]=m
    o.update(k); S.append(o)
st("Slide the bolts through two legs and the hub","Each bolt holds two opposite legs, and the bolts cross inside the hub. Keep the legs loose enough to swing.",[{"add":"bolts[0]","on":"hub","from":[0.837,-0.547,0]},{"add":"bolts[1]","on":"hub","from":[0.665,0.747,0]}])
d('build_it.tab.txt',{"title":"Build it","about":"Drill the tubes, print the parts, assemble","show":"build","format":"2.118",
"buy":[{"name":"Two-part epoxy","note":"For the pins, clips, rail seats and feet"},{"name":"Thin rubber or felt pads","note":"For the feet, about 18 x 32 mm","count":4},{"name":"Hook-and-loop strap","note":"About 45 cm, to hold the roll closed","count":1}],
"tools":["Drill with 4 and 5.2 mm bits","Hacksaw","File or sandpaper","3 mm hex key and 8 mm wrench","Tape measure and marker"],
"before":[{"title":"Print one link and one top clip first","note":"Push them on a real tube. One eye of the link should turn freely, the other should grip, and the clip should snap over the slat. Adjust the sizes before you print the rest."}],
"making":[
{"parts":["rail.part"],"steps":[{"title":"Cut two spare slat tubes to length","note":"No drilling. File off the burrs, since cut edges are sharp.","by":"saw","with":"hand"}]},
{"parts":["slat_tie.part"],"steps":[{"title":"Drill two slats sideways, 4 mm","note":"Straight through the middle of the tube's height, not from above. Drill both slats as a pair so their holes match. File off every burr.","by":"drill","with":"cordless"}]},
{"parts":["leg.part"],"steps":[{"title":"Drill each leg through its middle, 5.2 mm","by":"drill","with":"cordless"}]}],
"steps":[
{"title":"Start with the hub","moves":[{"add":"legs[0]","on":"hub","from":[-0.547,0.837,0]}]},
{"title":"Lay the other legs against its sides","note":"Rail seats marked A go with one opposite pair of legs, and B with the other.","moves":[{"add":"legs[2]","on":"hub","from":[0.547,-0.837,0]},{"add":"legs[1]","on":"hub","from":[-0.665,-0.747,0]},{"add":"legs[3]","on":"hub","from":[0.665,0.747,0]}]},
{"title":"Push a bolt through each pair","note":"Tighten the lock nuts until the legs swing with a little drag.","moves":[{"add":"bolts","on":"hub","from":"+z"},{"add":"nuts","on":"bolts[0]","from":"-z","by":"screw"}]},
{"title":"Glue on the feet and rail seats","note":"Dry-fit first with the rails in place and all feet flat on the floor, then glue. That sets every angle by itself.","moves":MV},
{"title":"Glue the clips onto the rails","note":"Slide two notched clips onto each rail, then glue a closed clip over each end, all mouths facing up. With the rails in their seats, push each notched clip against the outer side of its seat and glue it there. It should stop the leg from spreading, so use epoxy and let it cure fully.","moves":[{"add":"rails","on":"seats_a[0]","from":"+z","by":"snap"},{"add":"tie_clips","on":"rails[0]","from":"+z","glue":True},{"add":"clips","on":"rails[0]","from":"+z","glue":True}]},
{"title":"Chain the slats together","note":"Push each slat into its links until it stops. The two drilled slats are number 4 and number 23. Glue a pin through each of their holes, standing out evenly on both sides.","moves":[{"add":["slats","tie_slats"],"on":"rails[0]","from":"+z"},{"add":["links","caps"],"on":"slats[0]","from":"+z","by":"press"},{"add":"pins","on":"tie_slats[0]","from":"+z","glue":True}]}],
"flexible":["links","caps","clips","tie_clips","pins","slats","tie_slats","bolts","nuts"]})
open(P+'printer.txt','w').write(json.dumps({"name":"Creality 220 x 220","bed":[220,220,250]}))
