import json
it=[];at={'nalu':.72,'kimo':.70,'theo':.80,'mika':.76}
for i,n in enumerate(['kimo','nalu','theo','mika']):
    u=f'/public/models/{n}.glb'
    it+=[dict(url=u,vp=[i*450,0,450,520],az=0,el=5,d=8,fov=12.5,at=[0,at[n],0],anim='signature',t=.3,club='iron')]
    it+=[dict(url=u,vp=[i*450+k*225,520,225,360],az=[-50,-50][k],el=5,d=8,fov=12.5,at=[0,at[n],0],anim='run',t=[.05,.2][k],club='none') for k in(0,1)]
    it+=[dict(url=u,vp=[i*450+k*225,880,225,360],az=[0,90][k],el=5,d=8,fov=12.5,at=[0,at[n],0],anim='run',t=[.12,.3][k],club='none') for k in(0,1)]
json.dump(dict(out='/tmp/sig.png',w=1800,h=1240,bg='#d9ecd9',items=it),open('/tmp/sig.json','w'))
