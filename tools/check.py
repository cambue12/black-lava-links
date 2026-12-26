"""Numeric checks on the baked swings: hands on the grip, club face on the ball at impact, feet on the ground."""
import sys;sys.path.insert(0,'tools')
from moves import *
bad=0
for n in ('nalu','kimo','theo','mika'):
    r=Rig(n)
    for club in('driver','iron'):
        a=swing(r,club);L,_=SPEC[club];err=0;tip=[]
        for W,P in a['frames']:
            for S,at in(('L',.072),('R',.178)):
                g=r.grip[S];p=P['hand.'+S]+W['hand.'+S]@(g['p0']-r.J['hand.'+S]);ax=-W['club'][:,2];v=p-P['club'];err=max(err,np.linalg.norm(v-ax*(v@ax)))
        i=int(round(a['impact']*FPS));W,P=a['frames'][i];face=P['club']+W['club']@np.array([(.016 if club=='driver' else .010),0,-L]);sq=np.degrees(np.arccos(W['club'][0,0]));gap=a['ball'][0]-BALL-face[0]
        # finger pads against the grip surface
        g=r.grip['L'];d=[]
        for f in FNG[1:]:
            pos=r.J[f'{f}1.L'].copy()
            for k in(1,2,3):pos=pos+g['rot'][f'{f}{k}.L']@(r.J[f'{f}{k+1}.L']-r.J[f'{f}{k}.L']);w=pos-g['p0'];d.append(np.linalg.norm(w-g['a']*(w@g['a']))-RG-r.rf)
        off=np.linalg.norm(P['club']-W['club'][:,2]*L-a['head']);ok=off<.003 and err<.004 and abs(gap)<.003 and sq<1;bad+=not ok
        print(f"{n:5} {club:6} palm drift off grip {err*1000:4.1f} mm | face-to-ball gap at impact {gap*1000:5.1f} mm | head off line {off*1000:4.1f} mm | face angle {sq:4.1f} deg | finger gap mean {np.mean(np.abs(d))*1000:4.1f} mm | {'ok' if ok else 'FAIL'}")
sys.exit(bad)
