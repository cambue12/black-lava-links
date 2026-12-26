import json,sys
n=['nalu','kimo','theo','mika'];ex=['neutral','blink','smile','laugh','focus','wince','shock','smirk','sad','dizzy'];S=300
at={'nalu':1.03,'kimo':.98,'theo':1.16,'mika':1.08}
json.dump([dict(out='/tmp/ex.png',w=S*10,h=S*4,bg='#d9ecd9',items=[dict(url=f'/public/models/{c}.glb',vp=[j*S,i*S,S,S],az=8,lightRel=-35,d=3,fov=9.6,at=[0,at[c]-.02,0],face={} if e=='neutral' else {e:1}) for i,c in enumerate(n) for j,e in enumerate(ex)])],open('/tmp/ex.json','w'))
