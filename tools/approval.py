import json
at={'nalu':.72,'kimo':.70,'theo':.80,'mika':.76};order=['nalu','kimo','theo','mika'];bg={'nalu':'#ffc0d9','kimo':'#ffe08a','theo':'#b9eecb','mika':'#c0e4fb'}
# same layout as the character sheet: 2x2, four views each
sp=[];
for n in order: sp.append(dict(out=f'/tmp/a_{n}.png',w=1280,h=410,bg=bg[n],items=[dict(url=f'/public/models/{n}.glb',vp=[20+i*310,0,310,410],az=a,el=3,d=9,fov=10.6,at=[0,at[n]-.02,0],lightRel=-38) for i,a in enumerate([0,-38,-90,180])]))
sp.append(dict(out='/tmp/a_mono.png',w=1800,h=520,bg='#f5f2ea',items=[dict(url=f'/public/models/{n}.glb',vp=[i*450,0,450,520],az=0,el=4,d=8,fov=12.5,at=[0,at[n],0],mono=True,ground=False,anim='signature',t=.3,club='iron') for i,n in enumerate(['kimo','nalu','theo','mika'])]))
json.dump(sp,open('/tmp/approval.json','w'))
