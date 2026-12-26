import sys,json
n=sys.argv[1];az=float(sys.argv[2]) if len(sys.argv)>2 else 0;j=json.load(open(f'public/models/{n}.json'));sys.path.insert(0,'tools')
ST={'nalu':(.45,1.05,1.30,1.75,2.6),'kimo':(.40,.85,1.05,1.40,2.4),'theo':(.40,1.15,1.40,1.80,3.0),'mika':(.50,1.20,1.45,1.90,2.8)}[n];t0,tt,ti,tf,te=ST
ts=[0,t0+(tt-t0)*.4,tt,ti-.09,ti,ti+.075,ti+(tf-ti)*.55,tf,te-.3,te]
it=[dict(url=f'/public/models/{n}.glb',vp=[(i%5)*360,(i//5)*420,360,420],az=az,el=8,d=8,fov=13.5,at=[0,.72,.1],anim='swing',t=t,ball=j['ball'] if t<=ti+.001 else None,lightRel=-35-az if az else -40) for i,t in enumerate(ts)]
json.dump([dict(out=f'/tmp/film_{n}.png',w=1800,h=840,bg='#d9ecd9',items=it)],open(f'/tmp/film_{n}.json','w'))
