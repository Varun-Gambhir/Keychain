exec(open('cap.py').read().split('cap=read')[0])
pf=read('Pocket_Front').rotate((90,0,0)).translate((0,-7.3,4.175))
pb=read('Pocket_Back').rotate((90,0,0)).translate((0,-7.3,-6.274851))
for y in [-20.55,-21.55]:
 plug=M.batch_hull([M.cylinder(20,3.25,3.25,128).rotate((90,0,0)).translate((x,y,-1.715)) for x in [-9.925,-4.075]])
 print(plug.bounding_box())
 for h in [front,back,pf,pb]:print(h.min_gap(plug,4),(h^plug).volume())
