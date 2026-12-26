"""Pose solver + swing choreography, baked to keyframes. Rest rotations are identity, so world rotations map straight to skin."""
import sys;sys.path.insert(0,'tools')
import numpy as np,pickle
from scipy.interpolate import PchipInterpolator,CubicSpline
from base import FNG
from build import BONES,PAR,IX,export
from clubs import SPEC,RG
nz=lambda v:v/(np.linalg.norm(v)+1e-12)
def Rx(d):a=np.radians(d);c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(d):a=np.radians(d);c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(d):a=np.radians(d);c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def Raxis(k,d):
    k=nz(k);a=np.radians(d);K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def align(a,b):
    a=nz(a);b=nz(b);c=a@b
    if c<-.9999:return Raxis(np.cross(a,[1,0,0]) if abs(a[0])<.9 else np.cross(a,[0,1,0]),180)
    v=np.cross(a,b);K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def frame(d,n):d=nz(d);n=nz(n-d*(n@d));return np.c_[d,n,np.cross(d,n)]
class Rig:
    def __init__(s,n):
        d=pickle.load(open(f'build/{n}.pkl','rb'));s.n=n;s.J=J=d['J'];s.off={b:J[b]-(J[PAR[b]] if PAR[b] else 0) for b in BONES}
        s.rf=.0148*(d['c'].get('hand',1.42)/1.42);s.H={}
        for S,sg in(('L',1),('R',-1)):
            h=J['hand.'+S];k=nz(J['index1.'+S]-J['pinky1.'+S]);dd=J['middle1.'+S]-h;dd=nz(dd-k*(dd@k));nn=np.cross(dd,k)*sg
            kn=np.mean([J[f+'1.'+S] for f in FNG[1:]],0);s.H[S]=dict(k=k,d=dd,n=nn,kn=kn,F=np.c_[k,dd,nn])
        s.lenA=[np.linalg.norm(J['forearm.L']-J['upperarm.L']),np.linalg.norm(J['hand.L']-J['forearm.L'])];s.grip={S:s.solve_grip(S) for S in 'LR'}
    # -- fingers around the grip, in rest space -------------------------
    def solve_grip(s,S,delta=42):
        """finds the grip axis in the resting hand and the flex of every finger joint that wraps it"""
        J,h=s.J,s.H[S];sg=1 if S=='L' else -1;k,d,n=h['k'],h['d'],h['n'];D=RG+s.rf+.001
        a=nz(k*np.cos(np.radians(delta))+d*np.sin(np.radians(delta))*-1*-1*0+d*0);dl=np.radians(delta)
        # shaft runs across the palm: thumb side towards the club head, angled so the wrist sits up the grip
        a=nz(np.cos(dl)*k+np.sin(dl)*d);p0=h['kn']+n*(D+.010)+d*.008
        rot={};tips={}
        for fi,f in enumerate(FNG[1:]):
            q=[J[f'{f}{i}.{S}'] for i in(1,2,3,4)];R=np.eye(3);pos=q[0].copy();ax=np.cross(d,n);tot=0
            splay=nz(q[1]-q[0]);
            for i in range(3):
                seg=q[i+1]-q[i];best=None
                for ang in np.arange(tot,min(tot+112,265),2.):
                    Rt=Raxis(ax,ang);e=pos+Rt@seg;w=e-p0;dist=np.linalg.norm(w-a*(w@a));m=pos+Rt@seg*.5-p0;dm=np.linalg.norm(m-a*(m@a))
                    c=abs(dist-D)+max(0,D-.004-dm)*3
                    if best is None or c<best[0]-1e-5:best=(c,ang,e)
                tot=best[1];rot[f'{f}{i+1}.{S}']=Raxis(ax,tot);pos=best[2]
        # thumb lies down the top of the grip
        perp=-nz(d-a*(d@a));t=[J[f'thumb{i}.{S}'] for i in(1,2,3,4)];pos=t[0]
        w=pos-p0;base=p0+a*(w@a)
        for i,(al,lf) in enumerate(((.034,1.25),(.082,1.0),(.112,.98))):
            tgt=base+a*al+nz(perp*.9+n*[.10,.30,.45][i])*D*lf;R=align(t[i+1]-t[i],tgt-pos);rot[f'thumb{i+1}.{S}']=R;pos=pos+R@(t[i+1]-t[i])
        return dict(a=a,p0=p0,rot=rot,perp=perp)
    def hand_on_grip(s,S,butt,a,f,at,roll=0):
        """world rotation and wrist position that put this hand on the shaft at distance `at` from the butt"""
        g=s.grip[S];h=s.H[S];sg=1 if S=='L' else -1
        n_t=nz(-f*sg);n_t=Raxis(a,roll)@n_t
        n_r=h['n']-g['a']*(h['n']@g['a']);R=np.c_[a,n_t,np.cross(a,n_t)]@np.c_[g['a'],nz(n_r),np.cross(g['a'],nz(n_r))].T
        return R,butt+a*at-R@(g['p0']-s.J['hand.'+S])
    # -- full body -------------------------------------------------------
    def limb(s,b1,b2,b3,p1,p3,pole,W,P):
        J=s.J;r1=J[b2]-J[b1];r2=J[b3]-J[b2];l1,l2=np.linalg.norm(r1),np.linalg.norm(r2);v=p3-p1;D=np.linalg.norm(v);Dm=min(D,(l1+l2)*.9985);u=v/D
        c=(l1*l1+Dm*Dm-l2*l2)/(2*l1*Dm);c=np.clip(c,-1,1);pl=nz(pole-u*(pole@u));mid=p1+u*l1*c+pl*l1*np.sqrt(1-c*c);end=p1+u*Dm
        n0=np.cross(r1,r2);n1=np.cross(mid-p1,end-mid)
        if np.linalg.norm(n1)<1e-7:n1=np.cross(u,pl)*-1
        W[b1]=frame(mid-p1,n1)@frame(r1,n0).T;W[b2]=frame(end-mid,n1)@frame(r2,n0).T;P[b2]=mid;P[b3]=end;return end
    def pose(s,q):
        """q: high level pose; returns world rotations and positions"""
        J=s.J;W={};P={'root':np.zeros(3)};W['root']=np.eye(3);g=q.get
        P['hips']=J['hips']+np.array([g('hx',0),g('hy',0),g('hz',0)]);W['hips']=Rz(g('hipyaw',0))@Rx(g('hipbend',0))@Ry(g('hiproll',0))
        B=Rx(g('bend',0))@Ry(g('side',0));ch=B@Rz(g('chestyaw',0));mid=Rx(g('bend',0)*.55)@Ry(g('side',0)*.5)@Rz((g('hipyaw',0)+g('chestyaw',0))/2)
        W['spine']=mid;W['chest']=ch;fk=lambda b:P[PAR[b]]+W[PAR[b]]@s.off[b]
        P['spine']=fk('spine');P['chest']=fk('chest');P['neck']=fk('neck')
        hd=Rz(g('headyaw',0))@Rx(g('headpitch',0))@Ry(g('headroll',0));W['head']=hd
        from scipy.spatial.transform import Rotation as Ro,Slerp
        W['neck']=Slerp([0,1],Ro.from_matrix([ch,hd]))(.4).as_matrix();P['head']=fk('head')
        # legs
        for S,sg in(('L',1),('R',-1)):
            t=np.array(g('foot'+S,(0,0,0)),float)+J['foot.'+S];yaw=g('footyaw'+S,0);pt=g('heel'+S,0)
            Rf=Rz(yaw)@Rx(pt)
            if pt>0 and g('pivot',1): ball=J['toe.'+S]+[0,0,-.03]-J['foot.'+S];t=t+Rz(yaw)@ball-Rf@ball
            W['thigh.'+S]=None;P['thigh.'+S]=P['hips']+W['hips']@s.off['thigh.'+S]
            pole=Rz(yaw*.6+g('hipyaw',0)*.4)@np.array([sg*g('kneeout',.25),-1,.0]);s.limb('thigh.'+S,'shin.'+S,'foot.'+S,P['thigh.'+S],t,pole,W,P)
            W['foot.'+S]=Rf;W['toe.'+S]=Rz(yaw)@Rx(min(pt,0)+g('toe'+S,0)*1.) if pt>0 else Rf@Rx(g('toe'+S,0));P['toe.'+S]=fk('toe.'+S)
        # hands
        club=g('club');tg={};fng={}
        if club:
            butt,a,f=club;holds=g('hold','LR');at={'L':g('atL',.072),'R':g('atR',.178)}
            for S in holds: tg[S]=s.hand_on_grip(S,butt,a,f,at[S],g('roll'+S,0));fng[S]=s.grip[S]['rot']
        for S in 'LR':
            if S not in tg:
                w=np.array(g('wrist'+S),float);tg[S]=(None,w)
                fng[S]=s.finger_preset(S,g('fing'+S,'relax'))
        # club follows if the arms cannot reach
        for it in range(6 if club and g('fit',1) else 1):
            sh=0;c_=0
            for S,sg in(('L',1),('R',-1)):
                b='clavicle.'+S;P[b]=fk(b);v=ch@s.off['upperarm.'+S];d=tg[S][1]-(P[b]+v);W[b]=align(v,nz(v)+nz(d)*g('shrug',.30)*min(1,np.linalg.norm(d)/.35)+np.array([0,0,g('shrugup'+S,0)]))@ch
                P['upperarm.'+S]=fk('upperarm.'+S);d=tg[S][1]-P['upperarm.'+S];mx=sum(s.lenA)*.985;ex=np.linalg.norm(d)-mx
                if ex>0 and club and S in g('hold','LR'):sh=sh-nz(d)*ex;c_+=1
            if c_ and club:
                club=(club[0]+sh*.8,club[1],club[2])
                for S in g('hold','LR'):tg[S]=(tg[S][0],tg[S][1]+sh*.8)
        for S,sg in(('L',1),('R',-1)):
            pole=g('pole'+S);pole=ch@np.array([sg*.55,.35,-.9]) if pole is None else np.array(pole,float)
            s.limb('upperarm.'+S,'forearm.'+S,'hand.'+S,P['upperarm.'+S],tg[S][1],pole,W,P)
            R=tg[S][0]
            if R is None:
                R=W['forearm.'+S];ax=nz(P['hand.'+S]-P['forearm.'+S]);R=Raxis(ax,sg*g('hroll'+S,0))@R
                pm=g('palm'+S)
                if pm is not None:
                    pr=lambda v:nz(v-ax*(v@ax));c1=pr(R@s.H[S]['n']);c2=pr(np.array(pm,float));R=Raxis(ax,np.degrees(np.arctan2(np.cross(c1,c2)@ax,c1@c2)))@R
                h=s.H[S];R=R@Raxis(np.cross(h['d'],h['n']),g('hflex'+S,0))@Raxis(h['n'],sg*g('hdev'+S,0))
            # share wrist twist with the forearm
            ax=nz(P['hand.'+S]-P['forearm.'+S]);Q=R@W['forearm.'+S].T;v=Ro.from_matrix(Q).as_quat();tw=2*np.degrees(np.arctan2(v[:3]@ax,v[3]));tw=(tw+180)%360-180
            W['forearm.'+S]=Raxis(ax,np.clip(tw*.5,-75,75))@W['forearm.'+S];W['hand.'+S]=R
            for f in FNG:
                for i in(1,2,3): W[f'{f}{i}.{S}']=R@fng[S][f'{f}{i}.{S}']
        W['club']=np.eye(3)
        if club:butt,a,f=club;x=nz(f-a*(f@a));z=-a;W['club']=np.c_[x,np.cross(z,x),z];P['club']=butt
        else:P['club']=np.array([0,0,-5.])
        # cloth and hair follow
        tf={S:np.degrees(np.arcsin(np.clip(-(nz(P['shin.'+S]-P['thigh.'+S])@(W['hips']@[0,1.,0])),-1,1))) for S in 'LR'}
        ab={S:np.degrees(np.arcsin(np.clip((nz(P['shin.'+S]-P['thigh.'+S])@(W['hips']@[1.,0,0])),-1,1))) for S in 'LR'}
        fw=max(tf['L'],tf['R'],0);bk=max(-tf['L'],-tf['R'],0);H=W['hips']
        W['skirtF']=H@Rx(-fw*.75);W['skirtB']=H@Rx(bk*.75);W['skirtL']=H@Ry(-max(ab['L'],0)*.8);W['skirtR']=H@Ry(max(-ab['R'],0)*.8)
        W['shirtF']=H@Rx(-fw*.18);W['shirtB']=H@Rx(bk*.18)
        for b in BONES:
            if b not in W:W[b]=W[PAR[b]].copy()
        return W,P
    def finger_preset(s,S,name):
        d,n=s.H[S]['d'],s.H[S]['n'];ax=np.cross(d,n);C=dict(relax=[(14,18,14)]*4,fist=[(82,95,60)]*4,open=[(-4,2,2)]*4,shaka=[(84,96,60)]*3+[(-6,0,0)],point=[(0,2,2)]+[(84,96,60)]*3,hip=[(30,38,26)]*4)[name];o={};k=s.H[S]['k'];sg=1 if S=='L' else -1
        for i,f in enumerate(FNG[1:]):
            t=0
            for j in range(3):
                t+=C[i][j];sp={'open':(9,3,-4,-12),'shaka':(0,0,0,-22)}.get(name,(0,0,0,0))[i];o[f'{f}{j+1}.{S}']=Raxis(n,-sg*sp)@Raxis(ax,t)
        th={'fist':(55,75,95,30),'shaka':(-32,-34,-36,-26),'open':(-10,-10,-8,-14),'point':(50,70,90,25)}.get(name,(8,14,18,0))
        for j in range(3):o[f'thumb{j+1}.{S}']=Raxis(ax,th[j]*.55)@Raxis(n,-sg*(th[3] if name!='fist' else -25))
        return o
def quat(R):
    from scipy.spatial.transform import Rotation as Ro
    q=Ro.from_matrix(R).as_quat();q=np.c_[q[:,0],q[:,2],-q[:,1],q[:,3]]                 # z-up -> y-up
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0:q[i]*=-1
    return q
def bake(s,name,times,poses,faces=None):
    fr=[s.pose(q) for q in poses];tr=[]
    for b in BONES:
        Rl=np.array([(W[PAR[b]].T@W[b]) if PAR[b] else W[b] for W,P in fr]);q=quat(Rl)
        if np.abs(q-[0,0,0,1]).max()>1e-4:tr.append((b,'rotation',q))
        if b in('hips','club'):p=np.array([P[b] for W,P in fr]);tr.append((b,'translation',np.c_[p[:,0],p[:,2],-p[:,1]]))
    return dict(name=name,t=np.array(times),tracks=tr,frames=fr)
def curve(keys,times,kind=PchipInterpolator):
    """keys: list of (t,dict); channels hold their last value when a key omits them"""
    ch={}
    for t,d in keys:
        for k,v in d.items():ch.setdefault(k,[]).append((t,v))
    out=[{} for _ in times]
    for k,kv in ch.items():
        T=[a for a,_ in kv]
        if isinstance(kv[0][1],str):
            for i,t in enumerate(times):out[i][k]=[v for a,v in kv if a<=t+1e-9][-1]
            continue
        V=np.array([np.atleast_1d(v) for _,v in kv],float)
        y=kind(T,V)(np.clip(times,T[0],T[-1])) if len(T)>1 else np.repeat(V,len(times),0)
        for i in range(len(times)):out[i][k]=y[i] if y.shape[1]>1 else float(y[i,0])
    return out
