import sys,json,pickle,numpy as np
n=sys.argv[1];j=json.load(open(f'public/models/{n}.json'));fr=pickle.load(open(f'build/{n}_anim.pkl','rb'))[0]['frames'][0];p=(fr[1]['hand.L']+fr[1]['hand.R']+fr[1]['club'])/3
at=[float(p[0]),float(p[2])-.05,float(-p[1])+.04]
it=[dict(url=f'/public/models/{n}.glb',vp=[i*600,0,600,600],az=a,el=e,d=2.2,fov=9.5,at=at,anim='swing',t=0,ball=j['ball'],lightRel=-35) for i,(a,e) in enumerate([(0,15),(70,15),(-70,15)])]
json.dump(dict(out=f'/tmp/grip_{n}.png',w=1800,h=600,bg='#d9ecd9',items=it),open(f'/tmp/grip_{n}.json','w'))
