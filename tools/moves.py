"""Per-character choreography. python tools/moves.py nalu kimo theo mika"""
from anim import *
FPS=60;BALL=.024
def faces(keys,times):
    """keys: (t,{expr:weight}); expressions cross-fade"""
    names={k for _,d in keys for k in d};T=[t for t,_ in keys];out=[{} for _ in times]
    for n in names:
        y=np.interp(times,T,[d.get(n,0) for _,d in keys])
        for i,v in enumerate(y):
            if v>1e-3:out[i][n]=float(v)
    return out
class Swing:
    def __init__(s,rig,club='driver',r=.44,st=.0):
        s.g=rig;s.L,s.lie=SPEC[club];b=np.radians(s.lie);s.uc=np.array([0,-np.sin(b),-np.cos(b)]);J=rig.J
        z=s.L*np.cos(b)+.0;mid=.125;hz=z-mid*np.cos(b);s.mid=mid;s.C=np.array([0,-.08,J['upperarm.L'][2]-.02]);dz=s.C[2]-hz;A_=sum(rig.lenA);s.r=np.sqrt(((.90 if rig.n=='kimo' else .935)*A_)**2-(J['upperarm.L'][0]*.92)**2)+.085;al=np.arccos(np.clip(dz/s.r,-1,1));s.u=np.array([0,-np.sin(al),-np.cos(al)])
        H=s.C+s.r*s.u;head=H-s.uc*mid+s.uc*s.L;s.ball=head+np.array([(.016 if club=='driver' else .010)+BALL,-.052 if club=='driver' else -.046,(.050 if club=='driver' else BALL)-head[2]]);s.head=head
    def club(s,q):
        t,w=np.radians(q['th']),np.radians(q['th']+q['w']);x=np.array([1.,0,0]);H=s.C+s.r*(np.sin(t)*x+np.cos(t)*s.u)+np.array([q.get('ox',0),q.get('oy',0),q.get('oz',0)])
        a=np.sin(w)*x+np.cos(w)*s.uc;f=np.cos(w)*x-np.sin(w)*s.uc;f=Raxis(a,q.get('open',0))@f;return H-a*s.mid,a,f
P0=dict(th=0,w=0,ox=0,oy=0,oz=0,hx=0,hy=.03,hz=-.03,hipyaw=0,hipbend=8,chestyaw=0,bend=20,side=0,headyaw=4,headpitch=18,headroll=0,heelL=0,heelR=0,kneeout=.35)
W_=.070                                                             # stance half-widening
STYLE={
 'nalu':dict(top=(-146,-104),fin=(150,108),t=(.45,1.05,1.30,1.75,2.6),off=(-.04,-.14,.02),hop=.07,yaw=(-54,-100,42,8,92,122),loose=0,face=[(0,{}),(.3,{'focus':1}),(1.0,{'grit':1}),(1.28,{'grit':1}),(1.40,{'roar':1}),(1.75,{'roar':1}),(2.1,{'smile':1}),(2.6,{'smile':1})]),
 'kimo':dict(top=(-108,-74),fin=(118,82),t=(.40,.85,1.05,1.40,2.4),off=(-.05,-.10,.0),hop=0,yaw=(-32,-70,32,6,62,86),loose=0,face=[(0,{}),(.3,{'focus':1}),(.8,{'grit':1}),(1.04,{'grit':1}),(1.2,{'roar':.8}),(1.6,{'laugh':1}),(2.4,{'laugh':1})]),
 'theo':dict(top=(-158,-112),fin=(152,112),t=(.40,1.15,1.40,1.80,3.0),off=(-.04,-.18,.03),hop=.0,yaw=(-58,-100,42,16,104,140),loose=1,face=[(0,{}),(.35,{'smile':.0,'focus':.8}),(1.1,{'grit':1}),(1.38,{'wince':1}),(1.55,{'shock':1}),(2.2,{'shock':1}),(2.5,{'smile':1}),(3.0,{'smile':1})]),
 'mika':dict(top=(-136,-98),fin=(144,104),t=(.50,1.20,1.45,1.90,2.8),off=(-.04,-.13,.02),hop=0,yaw=(-48,-96,44,8,90,116),loose=0,face=[(0,{}),(.4,{'focus':.8}),(1.42,{'grit':.8}),(1.55,{'grit':.8}),(1.9,{'smirk':1}),(2.8,{'smirk':1})])}
def swing(rig,club='driver'):
    n=rig.n;S=STYLE[n];sw=Swing(rig,club);t0,tt,ti,tf,te=S['t'];(a,b),(c,d)=S['top'],S['fin'];ox,oy,oz=S['off'];hb,cb,hi,ci,hf,cf=S['yaw'];lo=S['loose'];T=np.arange(0,int(round(te*FPS))+1)/FPS
    k=1 if club=='driver' else .92;a*=k;c*=k
    K=[(0,dict(P0,th=-1,w=1)),
       (t0*.45,dict(th=-8,w=-20,hx=-.004,headpitch=20)),(t0*.8,dict(th=0,w=2,hx=.004)),(t0,dict(P0)),
       (t0+(tt-t0)*.38,dict(th=a*.36,w=b*.18,ox=ox*.2,oy=0,oz=0,hipyaw=hb*.35,chestyaw=cb*.5,hx=-.012,bend=21,headyaw=0,headpitch=18)),
       (tt-.05,dict(th=a*.97,w=b*.93,ox=ox,oy=oy,oz=oz,hipyaw=hb,chestyaw=cb,hx=-.030-.02*lo,hz=-.035,bend=17,side=-4-6*lo,heelL=18+14*lo,heelR=0,headyaw=-10,headpitch=15,headroll=4)),
       (tt+.03,dict(th=a,w=b,ox=ox,oy=oy,oz=oz,hipyaw=hb*.72,chestyaw=cb,hx=-.012,hz=-.045,heelL=8,bend=19)),
       (ti-.085,dict(th=a*.44,w=b*.92,ox=ox*.15,oy=oy*.1,oz=0,hipyaw=hi*.45,chestyaw=cb*.36,hx=.025,hz=-.050,heelL=0,heelR=6,bend=22,side=3)),
       (ti,dict(th=0,w=0,ox=0,oy=0,oz=0,hipyaw=hi,chestyaw=ci,hx=.040,hz=-.028,heelR=20,bend=18,side=7,headyaw=0,headpitch=20,headroll=-6)),
       (ti+.075,dict(th=c*.42,w=d*.12,ox=.02,oy=oy*.1,oz=0,hipyaw=hi*1.35,chestyaw=cf*.42,hx=.048,hz=-.015,heelR=32,bend=14,side=7,headyaw=8,headpitch=17)),
       (ti+(tf-ti)*.58,dict(th=c*.90,w=d*.72,ox=-ox*.8,oy=oy*.8,oz=oz,hipyaw=hf*.86,chestyaw=cf*.86,hx=.060,hz=-.008,heelR=52,bend=2,side=3,headyaw=46,headpitch=2,headroll=-4)),
       (tf,dict(th=c,w=d,ox=-ox+.07,oy=oy+.03,oz=oz+.05,hipyaw=hf,chestyaw=cf,hx=.064,hz=-.004,heelR=60,bend=-6,side=2,headyaw=62,headpitch=-4,headroll=-2)),
       (te,dict(th=c*.97,w=d*.94,ox=-ox+.06,oy=oy+.03,oz=oz+.03,hipyaw=hf*.97,chestyaw=cf*.96,hx=.060,hz=-.010,heelR=57,bend=-4,side=2,headyaw=64,headpitch=-6,headroll=0))]
    Q=curve(K,T);out=[]
    for i,(t,q) in enumerate(zip(T,Q)):
        q=dict(q);q['club']=sw.club(q);q['footL']=(W_,0,0);q['footR']=(-W_,0,0);q['footyawL']=14;q['footyawR']=-10+ (q['heelR']*.35);q['kneeout']=.30
        if S['hop'] and t>ti+.20:                                    # little jump out of the finish
            u=(t-ti-.20)/.46
            for j in(0,1):
                v=u-j*.98
                if 0<v<1:h=S['hop']*(1-.45*j)*4*v*(1-v);q['hz']+=h-.018*(v<.12);q['footL']=(W_,0,h);q['footR']=(-W_,0,h);q['heelL']=max(q['heelL'],h*420)
            if u>0:q['club']=(q['club'][0]+[0,0,q['footL'][2]],*q['club'][1:])
        if lo and t>tf:                                              # overbalance and catch it
            u=np.clip((t-tf)/.9,0,1);s_=np.sin(u*np.pi*3)*(1-u);q['side']+=9*s_;q['headroll']+=-14*s_;q['hx']+=.02*s_;q['footR']=(-W_+.0,.0,max(0,.05*np.sin(min(1,u*1.6)*np.pi)))
        out.append(q)
    A=bake(rig,'swing' if club=='driver' else 'swing_'+club,T,out);A['face']=faces(S['face'],T);A['impact']=ti;A['ball']=sw.ball.tolist();A['head']=sw.head;A['club']=club;return A
def loop(keys,D,n=None):
    """periodic keys: values repeat exactly"""
    T=np.arange(0,int(round(D*FPS))+1)/FPS;ks=[(t-D,d) for t,d in keys]+keys+[(t+D,d) for t,d in keys];return T,curve(ks,T,lambda a,b:CubicSpline(a,b))
def carry(rig,x=-.30,y=-.10,z=None,tilt=24):
    """club held in the right hand, head resting low and out in front"""
    z=z or rig.J['hand.R'][2]+.02;return np.array([x,y,z])
def signature(rig):
    """idle pose from the concept picture for each golfer"""
    n=rig.n;J=rig.J;zs=J['upperarm.L'][2];h=J['hips'][2];D=2.4;w=np.array
    base=dict(hx=0,hy=.0,hz=-.012,hipyaw=0,hipbend=0,chestyaw=0,bend=0,side=0,headyaw=0,headpitch=0,headroll=0,footL=(.03,0,0),footR=(-.03,0,0),footyawL=16,footyawR=-16,heelL=0,heelR=0,kneeout=.4)
    if n=='nalu':
        ks=[(0,dict(base,hx=-.015,side=5,headroll=-5,wristL=w([.285,-.19,zs+.085]))),(D/4,dict(base,hz=.012,hx=-.012,side=7,headroll=-7,wristL=w([.290,-.19,zs+.135]))),(D/2,dict(base,hx=-.015,side=5,headroll=-5,wristL=w([.285,-.19,zs+.085]))),(D*3/4,dict(base,hz=.012,hx=-.018,side=3,headroll=-3,wristL=w([.290,-.19,zs+.135])))]
        ex=dict(fingL='fist',poleL=(.5,.1,-1),palmL=(-.8,-.6,0),hold='R');cl=lambda t:(w([-.36,-.10,zs+.10]),nz(w([.28,.55,-.18])*-1+w([0,0,.9])),w([1.,0,0]))
        face=[(0,{'smile':1}),(1.9,{'smile':1}),(1.96,{'blink':1}),(2.04,{'blink':1}),(2.1,{'smile':1}),(D,{'smile':1})]
        cl=lambda q:(w([-.34,-.14,zs-.10]),nz(w([-.30,.10,1.])),w([1.,0,0]));at=.20
    if n=='kimo':
        ks=[(D*i/4,dict(base,hz=-.012-.010*(i%2),side=-3,headroll=[4,7,4,1][i],headpitch=-6-4*(i%2),bend=-3-3*(i%2),chestyaw=-4,wristR=w([-.42,-.12,zs+.165+.016*(i%2)]))) for i in range(4)]
        ex=dict(fingR='shaka',poleR=(-.7,.1,-1),palmR=(.15,-1,0),hold='L');cl=lambda q:(w([.40,-.15,zs-.27]),nz(w([.02,-.04,1.])),w([1.,0,0]));at=.10
        face=[(0,{'laugh':1}),(D,{'laugh':1})]
    if n=='theo':
        ks=[(D*i/8,dict(base,hx=.02,hz=-.012+.012*(i%2),side=-4,headroll=6+2*np.sin(i*np.pi/2),chestyaw=6,wristL=w([.475+.035*(-1)**i,-.14,zs+.175]))) for i in range(8)]
        ex=dict(fingL='open',poleL=(.8,.2,-1),palmL=(0,-1,0),hold='R');cl=lambda q:(w([-.40,-.17,zs-.25]),nz(w([-.62,.10,.62])),w([.7,0,.7]));at=.10
        face=[(0,{'smile':1}),(1.2,{'smile':1}),(1.26,{'blink':1}),(1.34,{'blink':1}),(1.4,{'smile':1}),(D,{'smile':1})]
    if n=='mika':
        ks=[(D*i/4,dict(base,hx=.022,hz=-.012-.005*(i%2),hiproll=-3,side=3,headroll=-5-1*(i%2),headyaw=-8,chestyaw=-6,wristR=w([-.222,-.050,h+.105+.004*(i%2)]))) for i in range(4)]
        ex=dict(fingR='hip',poleR=(-1,.45,-.1),hrollR=70,hflexR=62,hold='L',footyawL=26);cl=lambda q:(w([.33,-.17,.655]),nz(w([.10,-.10,-1.])),w([.3,-1.,0]));at=.085
        face=[(0,{'smirk':1}),(1.5,{'smirk':1}),(1.56,{'blink':1}),(1.64,{'blink':1}),(1.7,{'smirk':1}),(D,{'smirk':1})]
    T,Q=loop(ks,D);out=[]
    for q in Q:
        q=dict(q,**ex);q['club']=cl(q);q['at'+ex['hold']]=at;q['fit']=1;out.append(q)
    A=bake(rig,'signature',T,out);A['face']=faces(face,T);A['club']='iron';return A
def run(rig):
    n=rig.n;J=rig.J;D={'nalu':.52,'kimo':.50,'theo':.60,'mika':.54}[n];zs=J['upperarm.L'][2];T=np.arange(0,int(round(D*FPS))+1)/FPS;D=T[-1];out=[];st=.20*J['thigh.L'][2]/.46;up=n=='theo'
    for t in T:
        p=2*np.pi*t/D;q=dict(bend=16 if not up else 4,hy=0,hz=-.020+.030*np.cos(2*p+.6),hipyaw=9*np.sin(p),chestyaw=-14*np.sin(p),side=3*np.cos(p),headpitch=-2,headroll=-3*np.cos(p),headyaw=0,kneeout=.15,pivot=0)
        for S,ph in(('L',0),('R',np.pi)):
            c=np.cos(p+ph);s=np.sin(p+ph);lift=max(0,-s);y=-st*c*1.02+.02;z=.17*lift**.8*(J['thigh.L'][2]/.46);q['foot'+S]=(-.030 if S=='L' else .030,y,z);q['heel'+S]=62*lift*(.55-.45*c) -16*max(0,c)*(1-lift);q['footyaw'+S]=0
            sg=1 if S=='L' else -1;a=-c                                                 # arm opposes leg
            if up:q['wrist'+S]=np.array([sg*(.43+.03*np.sin(2*p+ph)),-.10-.07*c,zs+.19+.04*np.cos(2*p+ph)]);q['fing'+S]='open';q['pole'+S]=(sg,.3,-.5);q['palm'+S]=(0,-1,0)
            else:q['wrist'+S]=np.array([sg*(.27-.05*max(0,-a)),-.10+.21*a-.05,zs-.21+.13*max(0,-a)+.05*max(0,a)]);q['fing'+S]='fist';q['pole'+S]=(sg*.5,1,-.25);q['palm'+S]=(-sg,0,-.3)
        out.append(q)
    A=bake(rig,'run',T,out);A['face']=faces([(0,{'smile':1} if n in('nalu','theo') else {'focus':.5}),(D,{'smile':1} if n in('nalu','theo') else {'focus':.5})],T);return A
def small_swing(rig,kind):
    """putt and chip: same clock as the full swings, much smaller arcs"""
    club='putter' if kind=='putt' else 'wedge';sw=Swing(rig,club);t0,tt,ti,te=(.2,.62,.92,1.9) if kind=='putt' else (.25,.75,1.0,1.9);a=-26 if kind=='putt' else -62;w=0 if kind=='putt' else -34;T=np.arange(0,int(round(te*FPS))+1)/FPS
    p=dict(P0,bend=26 if kind=='putt' else 22,headpitch=26 if kind=='putt' else 20,headyaw=2)
    K=[(0,p),(t0,p),(tt,dict(th=a,w=w,chestyaw=a*.35,hipyaw=a*.10,hx=-.006)),(tt+.04,dict(th=a,w=w,chestyaw=a*.35,hipyaw=a*.08)),(ti,dict(th=0,w=0,chestyaw=0,hipyaw=4,hx=.01)),(ti+.22,dict(th=-a*.95,w=-w*.4,chestyaw=-a*.42,hipyaw=14 if kind=='chip' else 5,headyaw=6)),(ti+.55,dict(th=-a*.8,w=-w*.4,chestyaw=-a*.4,hipyaw=14 if kind=='chip' else 5,headyaw=52,headpitch=6,bend=14)),(te,dict(th=-a*.6,w=-w*.4,chestyaw=-a*.4,headyaw=58,headpitch=2,bend=12))];Q=curve(K,T);out=[]
    for q in Q:q=dict(q);q['club']=sw.club(q);q['footL']=(W_-.015,0,0);q['footR']=(-W_+.015,0,0);q['footyawL']=8;q['footyawR']=-8;out.append(q)
    A=bake(rig,kind,T,out);A['face']=faces([(0,{'focus':.8}),(ti+.1,{'focus':.8}),(ti+.5,{'neutral':0}),(te,{})],T);A.update(impact=ti,ball=sw.ball.tolist(),times=(t0,tt,ti,te));return A
def gestures(rig):
    n=rig.n;J=rig.J;zs=J['upperarm.L'][2];h=J['hips'][2];hz=J['head'][2];w=np.array;k=zs/.76;out=[];LS={'nalu':1,'kimo':.8,'theo':1.35,'mika':.75}[n]
    B=dict(hx=0,hy=0,hz=-.012,hipyaw=0,hipbend=0,chestyaw=0,bend=0,side=0,headyaw=0,headpitch=0,headroll=0,footL=w([.03,0,0.]),footR=w([-.03,0,0.]),footyawL=14,footyawR=-14,heelL=0,heelR=0,kneeout=.35,wristL=w([.30,-.05,zs-.36]),wristR=w([-.30,-.05,zs-.36]),fingL='relax',fingR='relax')
    sx=J['upperarm.L'][0]
    def L(x,y,z):return w([sx+x*k,y*k,zs+z*k])
    def R(x,y,z):return w([-sx-x*k,y*k,zs+z*k])
    def go(name,D,keys,face,ex={},per=False,fps=30):
        T=np.arange(0,int(round(D*fps))+1)/fps;ks=[(0,B)]+[(t,d) for t,d in keys] if keys[0][0]>0 else [(0,dict(B,**keys[0][1]))]+keys[1:]
        if per:ks=ks+[(D,ks[0][1])]
        Q=curve(ks,T);A=bake(rig,name,T,[dict(q,**ex) for q in Q]);A['face']=faces(face,T);out.append(A)
    up=dict(palmL=(-1,-.2,0),palmR=(1,-.2,0))
    go('idle',3.2,[(0,{}),(.8,dict(hz=-.022,headyaw=10,wristL=L(.14,-.06,-.37),wristR=R(.14,-.06,-.37))),(1.6,dict(hz=-.010,headyaw=8,side=1.5)),(2.4,dict(hz=-.022,headyaw=-10))],[(0,{}),(1.1,{}),(1.16,{'blink':1}),(1.24,{'blink':1}),(1.3,{}),(3.2,{})],per=True)
    go('jump',.8,[(0,dict(hz=-.07,bend=14,wristL=L(.12,.12,-.30),wristR=R(.12,.12,-.30))),(.12,dict(hz=.02,bend=-4,wristL=L(.18,-.14,.14),wristR=R(.18,-.14,.14),footL=w([.03,0,.02]),footR=w([-.03,0,.0]),heelL=25,heelR=35)),(.42,dict(hz=.03,bend=6,footL=w([.05,-.08,.13]),footR=w([-.05,.06,.09]),wristL=L(.24,-.05,.10),wristR=R(.24,-.05,.10),heelL=10,heelR=40)),(.8,dict(hz=-.04,bend=10,footL=w([.05,-.02,.0]),footR=w([-.05,.02,.0]),heelL=0,heelR=0,wristL=L(.25,-.04,-.12),wristR=R(.25,-.04,-.12)))],[(0,{}),(.15,{'smile':1}),(.8,{'smile':.6})],dict(fingL='open',fingR='open',pivot=0))
    go('surf',1.2,[(0,dict(hz=-.085,hipyaw=62,chestyaw=34,bend=12,side=-6,headyaw=6,footL=w([-.06,-.17,0]),footR=w([.06,.17,0]),footyawL=70,footyawR=60,wristL=L(.16,-.26,-.02),wristR=R(.10,.26,.02),kneeout=.6)),(.6,dict(hz=-.105,side=7,chestyaw=26,wristL=L(.18,-.22,.10),wristR=R(.12,.28,-.08)))],[(0,{'smile':1}),(1.2,{'smile':1})],dict(fingL='open',fingR='shaka',pivot=0),per=True)
    # a flat one-handed swipe with the club
    sb=[(0,dict(chestyaw=-46,hipyaw=-24,hx=-.02,wristL=L(.12,-.20,-.14))),(.10,dict(chestyaw=-64,hipyaw=-30,hz=-.04)),(.20,dict(chestyaw=8,hipyaw=16,hx=.02,bend=12)),(.30,dict(chestyaw=66,hipyaw=40,bend=8,hx=.03,wristL=L(.16,.12,-.10))),(.55,dict(chestyaw=30,hipyaw=16,hx=0,bend=2,hz=-.012))];T=np.arange(0,.55*60+1)/60;Q=curve([(0,dict(B,**sb[0][1]))]+sb[1:],T);qs=[]
    for t,q in zip(T,Q):
        u=np.interp(t,[0,.10,.20,.30,.55],[-118,-140,-10,118,70]);a=np.radians(u);H=w([.02+np.sin(a)*(sx+.22*k),-.05-np.cos(a)*.30*k,zs-.16*k]);b=np.radians(np.interp(t,[0,.10,.20,.30,.55],[-150,-185,-8,150,110]));d=nz(w([np.sin(b),-np.cos(b),.02+.18*(1-np.exp(-((u+10)/70)**2))]));q=dict(q,hold='R',atR=.10,club=(H-d*.10,d,nz(np.cross(w([0,0,1.]),d))),fingL='fist');qs.append(q)
    A=bake(rig,'bump',T,qs);A['face']=faces([(0,{'focus':1}),(.2,{'laugh':1}),(.55,{'smile':1})],T);out.append(A)
    go('ko',1.5,[(0,dict(bend=-10,side=6)),(.12,dict(hz=.05,hipbend=-30,bend=-34,headpitch=-34,footL=w([.05,-.20,.10]),footR=w([-.05,-.12,.05]),wristL=L(.26,-.10,.16),wristR=R(.26,-.10,.16))),(.34,dict(hy=.14,hz=-h+.17,hipbend=-74,bend=-80,headpitch=-62,footL=w([.10,-.24,.24]),footR=w([-.06,-.22,.14]),wristL=L(.24,.22,-.42),wristR=R(.24,.24,-.42),heelL=-40,heelR=-30)),(.46,dict(hz=-h+.21,footL=w([.12,-.20,.08]),footR=w([-.10,-.18,.04]))),(.56,dict(hz=-h+.17,hipbend=-80,bend=-84,headpitch=-70,headroll=8,footL=w([.12,-.16,.02]),footR=w([-.12,-.16,.02]))),(.95,dict(hz=-h+.17,headroll=-10)),(1.2,dict(hy=.06,hz=-.20*k,hipbend=-10,bend=24,headpitch=10,headroll=0,footL=w([.05,-.10,0]),footR=w([-.05,-.02,0]),heelL=0,heelR=20,wristL=L(.06,-.24,-.34),wristR=R(.10,-.06,-.40))),(1.5,dict(B,hz=-.03,bend=6))],[(0,{'shock':1}),(.3,{'shock':1}),(.42,{'dizzy':1}),(1.15,{'dizzy':1}),(1.4,{'wince':.6}),(1.5,{})],dict(fingL='open',fingR='open',pivot=0),fps=40)
    go('throw',.55,[(0,dict(chestyaw=-40,hipyaw=-20,wristR=R(.18,.14,.16),wristL=L(.02,-.34,.04))),(.12,dict(chestyaw=-58,hipyaw=-26,wristR=R(.14,.22,.24),hx=-.02,footL=w([.05,-.10,.05]))),(.24,dict(chestyaw=34,hipyaw=20,bend=20,wristR=w([-.02,-.42*k,zs+.05*k]),hx=.02,wristL=L(.16,.10,-.16),footL=w([.05,-.13,0]),heelR=30)),(.55,dict(chestyaw=20,hipyaw=10,bend=10,wristR=w([.05,-.30*k,zs-.22*k])))],[(0,{'focus':1}),(.25,{'smile':1}),(.55,{'smile':1})],dict(fingL='open',fingR='relax'))
    go('sit',2.,[(0,dict(hz=-h+.30*k,hy=.05,hipbend=-6,bend=2,footL=w([.02,-.30*k,.03]),footR=w([-.02,-.30*k,.03]),wristL=w([.13,-.36*k,zs-.20*k]),wristR=w([-.13,-.36*k,zs-.20*k]),kneeout=.12,footyawL=4,footyawR=-4)),(.5,dict(side=3,headroll=4)),(1.0,dict(side=0,headroll=0)),(1.5,dict(side=-3,headroll=-4))],[(0,{'smile':1}),(2,{'smile':1})],dict(fingL='fist',fingR='fist',pivot=0,palmL=(-.4,-1,0),palmR=(.4,-1,0)),per=True)
    go('watch',2.4,[(0,dict(wristR=w([-.17,-.33*k,hz+.20*k]),headpitch=-14,bend=-5,hx=.015,wristL=L(.09,-.02,-.24))),(1.2,dict(headpitch=-17,headyaw=10,hx=-.012))],[(0,{'focus':.4}),(2.4,{'focus':.4})],dict(fingR='open',fingL='hip',palmR=(0,-.2,-1),poleR=(-1,.1,-.2),poleL=(1,.5,-.2),hflexL=55),per=True)
    go('cheer1',1.9,[(0,dict(hz=-.07,bend=12,wristR=R(.04,-.16,-.18),wristL=L(.06,-.14,-.20))),(.22,dict(hz=.10*LS+.02,bend=-8,wristR=R(.06,-.10,.40),footL=w([.03,.02,.10*LS]),footR=w([-.05,.10,.14*LS]),heelL=20,heelR=50,headpitch=-14)),(.48,dict(hz=-.06,bend=10,footL=w([.05,0,0]),footR=w([-.05,0,0]),heelL=0,heelR=0,wristR=R(.03,-.24,.02))),(.70,dict(hz=-.01,wristR=R(.05,-.14,.30))),(.95,dict(hz=-.05,wristR=R(.03,-.26,.0))),(1.2,dict(hz=-.01,wristR=R(.05,-.14,.30))),(1.9,dict(hz=-.012,bend=0,headpitch=0,wristR=R(.05,-.20,.16)))],[(0,{'smile':1}),(.2,{'laugh':1}),(1.9,{'smile':1})],dict(fingR='fist',fingL='fist',palmR=(1,-.3,0)))
    go('cheer2',1.6,[(0,dict(wristL=L(.10,-.08,.36),wristR=R(.10,-.08,.36),hz=-.05,side=6)),(.2,dict(hz=.05*LS,footL=w([.04,0,.05*LS]),footR=w([-.04,0,.05*LS]),side=0,headpitch=-10)),(.4,dict(hz=-.05,footL=w([.04,0,0]),footR=w([-.04,0,0]),side=-7,headroll=6)),(.6,dict(hz=.05*LS,footL=w([.04,0,.05*LS]),footR=w([-.04,0,.05*LS]),side=0)),(.8,dict(hz=-.05,footL=w([.04,0,0]),footR=w([-.04,0,0]),side=6,headroll=-6)),(1.2,dict(hz=.02,side=-4))],[(0,{'laugh':1}),(1.6,{'laugh':1})],dict(fingL='open',fingR='open',palmL=(0,-1,0),palmR=(0,-1,0)),per=True)
    go('cheer3',1.8,[(0,dict(hz=-.06,wristL=L(.12,-.16,-.10),wristR=R(.12,-.16,-.10))),(.3,dict(hipyaw=120,chestyaw=100,headyaw=110,hz=.02,wristL=L(-.02,-.10,-.10),wristR=R(-.02,-.10,-.10))),(.62,dict(hipyaw=360,chestyaw=360,headyaw=360,hz=-.05)),(.85,dict(wristR=w([-.10,-.40*k,zs+.10*k]),wristL=L(.06,-.04,-.24),side=-7,hx=.03)),(1.8,dict(side=-6,hz=-.02))],[(0,{'smile':1}),(.7,{'smirk':1}),(1.8,{'smirk':1})],dict(fingR='point',fingL='hip',pivot=0,footyawL=14))
    go('cheer4',2.0,[(0,dict(wristL=L(.12,-.20,.02),wristR=R(.12,-.20,.02),side=8,hx=.04,hipyaw=14)),(.25,dict(wristL=L(.05,-.20,.16),wristR=R(.18,-.16,-.12),side=0,hx=0,hz=-.05)),(.5,dict(wristL=L(.12,-.20,.02),wristR=R(.12,-.20,.02),side=-8,hx=-.04,hipyaw=-14,hz=-.01)),(.75,dict(wristL=L(.18,-.16,-.12),wristR=R(.05,-.20,.16),side=0,hx=0,hz=-.05)),(1.0,dict(side=8,hx=.04,hipyaw=14,hz=-.01,wristL=L(.12,-.20,.02),wristR=R(.12,-.20,.02))),(1.25,dict(wristL=L(.05,-.20,.16),wristR=R(.18,-.16,-.12),side=0,hx=0,hz=-.05)),(1.5,dict(side=-8,hx=-.04,hipyaw=-14,hz=-.01,wristL=L(.12,-.20,.02),wristR=R(.12,-.20,.02))),(1.75,dict(side=0,hx=0,hz=-.05))],[(0,{'smile':1}),(2,{'smile':1})],dict(fingL='shaka',fingR='shaka',palmL=(-.3,-1,0),palmR=(.3,-1,0)),per=True)
    go('sad1',2.2,[(0,{}),(.4,dict(bend=26,headpitch=30,hz=-.05,wristL=L(-.02,-.24,-.40),wristR=R(-.02,-.24,-.40))),(1.0,dict(headyaw=14)),(1.5,dict(headyaw=-14)),(2.2,dict(headyaw=0,bend=22))],[(0,{}),(.3,{'sad':1}),(2.2,{'sad':1})])
    go('sad2',2.2,[(0,{}),(.25,dict(wristL=w([.13,-.16*k,hz+.22*k]),wristR=w([-.13,-.16*k,hz+.22*k]),bend=-10,headpitch=-12)),(.6,dict(hz=-.16*k,bend=16,headpitch=16,heelL=30,heelR=30)),(1.4,dict(side=5)),(2.2,dict(side=-4,hz=-.10*k))],[(0,{'shock':1}),(.6,{'shock':1}),(.9,{'wince':1}),(2.2,{'sad':1})],dict(fingL='open',fingR='open',palmL=(-1,0,0),palmR=(1,0,0)))
    go('sad3',1.8,[(0,{}),(.2,dict(footR=w([-.04,-.04,.16]),wristL=L(.08,-.14,-.12),wristR=R(.08,-.14,-.12),bend=8,headpitch=8)),(.34,dict(footR=w([-.04,-.04,0]),hz=-.05)),(.55,dict(footR=w([-.04,-.04,.16]),hz=-.01)),(.69,dict(footR=w([-.04,-.04,0]),hz=-.05)),(.9,dict(footR=w([-.04,-.04,.14]),hz=-.01)),(1.04,dict(footR=w([-.04,-.04,0]),hz=-.05,bend=14)),(1.8,dict(hz=-.02,bend=4,headyaw=-26,headpitch=-4))],[(0,{'focus':1}),(1.1,{'wince':1}),(1.8,{'focus':1})],dict(fingL='fist',fingR='fist'))
    go('shaka',2.0,[(0,dict(wristR=R(.22,-.12,.17),side=-3,headroll=5)),(.25,dict(wristR=R(.18,-.12,.19),headroll=8)),(.5,dict(wristR=R(.25,-.12,.17),headroll=4)),(.75,dict(wristR=R(.18,-.12,.19),headroll=8)),(1.0,dict(wristR=R(.25,-.12,.17),headroll=4)),(1.5,dict(wristR=R(.20,-.12,.18)))],[(0,{'laugh':1}),(2,{'laugh':1})],dict(fingR='shaka',palmR=(.15,-1,0)),per=True)
    c=[];
    for i in range(6):c+=[(i*.3+(.0 if i else 0),dict(wristL=w([.15,-.30*k,zs-.02*k]),wristR=w([-.15,-.30*k,zs-.02*k]),hz=-.012)),(i*.3+.15,dict(wristL=w([.045,-.33*k,zs+.02*k]),wristR=w([-.045,-.33*k,zs+.02*k]),hz=-.03))]
    go('clap',1.8,c,[(0,{'smile':1}),(1.8,{'smile':1})],dict(fingL='open',fingR='open',palmL=(-1,0,0),palmR=(1,0,0)),per=True)
    go('laugh',2.0,[(0,dict(bend=-8,headpitch=-12,wristL=w([.12,-.24*k,zs-.26*k]),wristR=w([-.10,-.26*k,zs-.22*k])))]+[(.2+.2*i,dict(bend=(-12 if i%2 else -4),headpitch=(-18 if i%2 else -8),hz=(-.03 if i%2 else -.01))) for i in range(8)],[(0,{'laugh':1}),(2,{'laugh':1})],dict(fingL='hip',fingR='hip',palmL=(-.6,1,0),palmR=(.6,1,0)),per=True)
    go('facepalm',2.0,[(0,{}),(.25,dict(wristR=w([-.10,-.36*k,hz+.06*k]),bend=8,headpitch=14)),(.8,dict(headyaw=-9)),(1.2,dict(headyaw=9)),(1.6,dict(headyaw=-5)),(2.0,dict(headyaw=0))],[(0,{}),(.3,{'wince':1}),(2,{'wince':.8})],dict(fingR='open',palmR=(.1,1,0)))
    go('hula',2.4,[(0,dict(hx=.05,hipyaw=10,side=-6,wristL=L(.18,-.20,.06),wristR=w([.02,-.30*k,zs-.04*k]))),(.6,dict(hx=0,hy=-.03,hz=-.05,wristL=L(.10,-.24,.0),wristR=R(.06,-.26,-.02))),(1.2,dict(hx=-.05,hy=0,hz=-.012,hipyaw=-10,side=6,wristL=w([-.02,-.30*k,zs-.04*k]),wristR=R(.18,-.20,.06))),(1.8,dict(hx=0,hy=.03,hz=-.05,wristL=L(.06,-.26,-.02),wristR=R(.10,-.24,.0)))],[(0,{'smile':1}),(2.4,{'smile':1})],dict(fingL='open',fingR='open',palmL=(0,-.3,-1),palmR=(0,-.3,-1)),per=True)
    go('point',1.8,[(0,{}),(.18,dict(wristR=w([-.12,-.40*k,zs+.06*k]),chestyaw=22,hipyaw=10,hx=.02,wristL=L(.06,-.02,-.24))),(.7,dict(wristR=w([-.12,-.37*k,zs+.08*k]))),(1.0,dict(wristR=w([-.12,-.41*k,zs+.06*k]))),(1.8,dict(wristR=w([-.12,-.40*k,zs+.06*k])))],[(0,{'smirk':1}),(.3,{'laugh':1}),(1.8,{'laugh':1})],dict(fingR='point',fingL='hip',palmR=(1,0,-.3)))
    return out
if __name__=='__main__':
    import json,os
    for n in sys.argv[1:]:
        r=Rig(n);S=STYLE[n]['t'];D=swing(r);I=swing(r,'iron');P=small_swing(r,'putt');C=small_swing(r,'chip');A=[D,I,signature(r),run(r),P,C]+gestures(r);export(n,A)
        json.dump(dict(impact=D['impact'],ball=D['ball'],ironImpact=I['impact'],ironBall=I['ball'],sw={'swing':dict(t=[S[0],S[1],S[2],S[4]],b=D['ball']),'swing_iron':dict(t=[S[0],S[1],S[2],S[4]],b=I['ball']),'putt':dict(t=P['times'],b=P['ball']),'chip':dict(t=C['times'],b=C['ball'])}),open(f'public/models/{n}.json','w'))
        pickle.dump([{k:a[k] for k in('name','t','frames')} for a in A[:4]],open(f'build/{n}_anim.pkl','wb'));print(n,len(A),'clips',os.path.getsize(f'public/models/{n}.glb')//1024,'KB')
