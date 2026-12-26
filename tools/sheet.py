import sys,json
n=sys.argv[1:];S=520;out=[];bg={'nalu':'#ffc2d8','kimo':'#ffe08a','theo':'#b9eecb','mika':'#c0e4fb'}
for r,c in enumerate(n): out+=[dict(url=f'/public/models/{c}.glb',vp=[i*450,r*S,450,S],az=a,d=7,fov=13,at=[0,.74,0]) for i,a in enumerate([0,35,90,180])]
face=[dict(url=f'/public/models/{c}.glb',vp=[i*900,0,900,900],az=-18 if i%2 else 20,d=3,fov=12,at=[0,{'nalu':1.03,'kimo':.98,'theo':1.16,'mika':1.08}[c],0]) for i,c in enumerate(n)]
json.dump([dict(out='/tmp/sheet.png',w=1800,h=S*len(n),items=out,bg='#d9ecd9'),dict(out='/tmp/face.png',w=900*len(n),h=900,bg='#d9ecd9',items=face)],open('/tmp/sheet.json','w'))
