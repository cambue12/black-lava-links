"""MakeHuman CC0 base mesh -> party-game proportions, plus the shared skeleton."""
import numpy as np
from mh import load
V0,F0,G0,SK,W0=load()
J0={k:V0[v].mean(0) for k,v in SK['joints'].items()}
BF=np.array([f for f,g in zip(F0,G0) if g=='body']);NB=BF.max()+1
TRI=np.r_[BF[:,[0,1,2]],BF[:,[0,2,3]]]
B0={k:(J0[b['head']],J0[b['tail']]) for k,b in SK['bones'].items()}
FNG=['thumb','index','middle','ring','pinky']
def joints(c):
    """new joint positions in metres; c = character parameters"""
    g=c.get
    lz=g('leg',1.);hip=.46*lz;tz=g('torso',1.)
    sh=g('shoulder',.158);J={}
    J['hips']=(0,.005,hip+.03);J['spine']=(0,.0,hip+.10*tz);J['chest']=(0,.0,hip+.20*tz)
    J['neck']=(0,.014,hip+.325*tz);J['head']=(0,.0,hip+.362*tz)
    zs=hip+.30*tz;a=g('arm',1.)
    J['clavicle']=(.03,.0,zs+.005);J['upperarm']=(sh,.012,zs)
    J['forearm']=(sh+.150*a,.018,zs-.150*a);J['hand']=(sh+.278*a,-.018,zs-.288*a)
    hx=g('hipw',.092)
    J['thigh']=(hx,.0,hip);J['shin']=(hx+.008,-.012,hip*.56);J['foot']=(hx+.014,.022,.105);J['toe']=(hx+.024,-.125,.04);J['toe_end']=(hx+.028,-.22,.04)
    return {k:np.array(v,float) for k,v in J.items()}
def rotab(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
    return np.eye(3)+K+K@K/(1+c)
def warp(c):
    J=joints(c);fat=c.get('limb',1.);hs=c.get('hand',1.42)*.1
    X={}   # MH bone -> (new head,new tail,radial scale, frame)
    def seg(n,h,t,r): X[n]=(np.array(h,float),np.array(t,float),r)
    z=lambda k:J[k][2]
    tw=c.get('tw',.082)
    lv=[('spine05','hips'),('spine04','spine'),('spine03',None),('spine02','chest'),('spine01',None)]
    P=lambda k,o=(0,0,0):J[k]+np.array(o)
    hp=J['hips'];ch=J['chest'];nk=J['neck'];sp=J['spine']
    seg('root',hp+[0,.06,0],hp,tw);seg('spine05',hp,(hp+sp)/2,tw);seg('spine04',(hp+sp)/2,sp,tw);seg('spine03',sp,ch,tw)
    m=(ch*.45+nk*.55);seg('spine02',ch,m,tw);seg('spine01',m,nk,tw)
    n1=nk*.67+J['head']*.33;n2=nk*.33+J['head']*.67
    nr=.082;seg('neck01',nk,n1,nr);seg('neck02',n1,n2,nr);seg('neck03',n2,J['head'],nr);seg('head',J['head'],J['head']+[0,0,.1],.06)
    for S,s in (('L',1),('R',-1)):
        M=np.array([s,1,1]);j=lambda k:J[k]*M
        seg('clavicle.'+S,j('clavicle'),j('upperarm')*.7+j('clavicle')*.3,tw)
        ua,fo,ha=j('upperarm'),j('forearm'),j('hand')
        seg('shoulder01.'+S,j('upperarm')*.7+j('clavicle')*.3,ua,tw*1.05)
        u=ua+(fo-ua)*.35;seg('upperarm01.'+S,ua,u,.092*fat);seg('upperarm02.'+S,u,fo,.10*fat)
        w=(fo+ha)/2;seg('lowerarm01.'+S,fo,w,.112*fat);seg('lowerarm02.'+S,w,ha,.128*fat)
        # hand: rigid frame, scaled up
        h0,_=B0['wrist.'+S];R=rotab(B0['lowerarm02.'+S][1]-B0['lowerarm01.'+S][0],ha-fo)
        k_=R@(B0['finger2-1.'+S][0]-B0['finger5-1.'+S][0]);k_=k_/np.linalg.norm(k_)
        def T(p,ha=ha,R=R,h0=h0,k_=k_):
            q=R@((p-h0)*hs);l=np.linalg.norm(q);return ha+q+k_*(q@k_)*.20*min(1,l/.11)
        for b in SK['bones']:
            if b.endswith('.'+S) and (b.startswith('finger') or b.startswith('metacarpal') or b.startswith('wrist')):
                X[b]=('hand',T,R,hs)
        th,sn,ft=j('thigh'),j('shin'),j('foot')
        seg('pelvis.'+S,hp,th,tw);k=th+(sn-th)*.2
        seg('upperleg01.'+S,th,k,.088*fat);seg('upperleg02.'+S,k,sn,.092*fat)
        k=(sn+ft)/2;seg('lowerleg01.'+S,sn,k,.108*fat);seg('lowerleg02.'+S,k,ft,.135*fat)
        seg('foot.'+S,ft,j('toe'),.10);
        for b in SK['bones']:
            if b.startswith('toe') and b.endswith('.'+S): seg(b,j('toe'),j('toe_end'),.05)
        seg('breast.'+S,m,m+[0.03*s,-.05,0],tw)
    par=lambda b:SK['bones'][b]['parent']
    out=np.zeros((NB,3));tot=np.zeros(NB)
    for b,wl in W0.items():
        t=b
        while t not in X: t=par(t)
        i=np.array([x[0] for x in wl]);w=np.array([x[1] for x in wl]);k=i<NB;i,w=i[k],w[k];v=V0[i]
        if t.startswith('breast'): t='spine02'
        if isinstance(X[t][0],str):
            _,T,R,s=X[t]; o=X_apply_hand(b,v,T,R,s,c)
        else:
            nh,nt,r=X[t];h,tt=B0[t]
            if t.startswith('spine') or t.startswith('neck') or t in('root','head') or t.startswith('pelvis') or t.startswith('clav'):
                L=(nt[2]-nh[2])/(tt[2]-h[2]) if t[:5] in('spine','neck0') else r
                q=v-h; o=nh+q*np.array([r*c.get('twx',1),r,L if abs(L)<.3 else r])
            else:
                R=rotab(tt-h,nt-nh);ax=(nt-nh)/np.linalg.norm(nt-nh);L=np.linalg.norm(nt-nh)/np.linalg.norm(tt-h)
                q=(v-h)@R.T;al=q@ax;o=nh+(q-al[:,None]*ax)*r+(al*L)[:,None]*ax
        out[i]+=o*w[:,None];tot[i]+=w
    out/=tot[:,None]
    # finger joints
    for S,s in (('L',1),('R',-1)):
        h0=B0['wrist.'+S][0];R=X['wrist.'+S][2]
        for a in range(5):
            for b in range(3):
                n=f'finger{a+1}-{b+1}.{S}';J[f'{FNG[a]}{b+1}.{S}']=X[n][1](B0[n][0])
            J[f'{FNG[a]}4.{S}']=X[n][1](B0[n][1])
    for k in ['clavicle','upperarm','forearm','hand','thigh','shin','foot','toe','toe_end']:
        p=J.pop(k);J[k+'.L']=p;J[k+'.R']=p*[-1,1,1]
    return out,J
def X_apply_hand(b,v,T,R,s,c):
    o=np.array([T(p) for p in v])
    if b.startswith('finger'):   # thicken fingers around their own axis
        h,t=(T(x) for x in B0[b]);ax=(t-h)/np.linalg.norm(t-h);q=o-h;al=(q@ax)[:,None]*ax;o=h+al+(q-al)*c.get('finger',1.20)
    return o
# ---- shared skeleton -------------------------------------------------------
PARENT={'root':None,'hips':'root','spine':'hips','chest':'spine','neck':'chest','head':'neck'}
for S in 'LR':
    PARENT.update({f'clavicle.{S}':'chest',f'upperarm.{S}':f'clavicle.{S}',f'forearm.{S}':f'upperarm.{S}',f'hand.{S}':f'forearm.{S}',
      f'thigh.{S}':'hips',f'shin.{S}':f'thigh.{S}',f'foot.{S}':f'shin.{S}',f'toe.{S}':f'foot.{S}'})
    for f in FNG:
        for i in (1,2,3): PARENT[f'{f}{i}.{S}']=f'hand.{S}' if i==1 else f'{f}{i-1}.{S}'
def mapbone(b):
    S=b[-1] if b[-2:-1]=='.' else ''
    if b.startswith('finger'): return f'{FNG[int(b[6])-1]}{b[8]}.{S}'
    for a,t in (('metacarpal','hand'),('wrist','hand'),('lowerarm','forearm'),('upperarm','upperarm'),('shoulder01','upperarm'),('clavicle','clavicle'),('upperleg','thigh'),('lowerleg','shin'),('foot','foot'),('toe','toe')):
        if b.startswith(a): return t+'.'+S
    if b.startswith('pelvis') or b in('root','spine05'): return 'hips'
    if b=='spine04': return 'spine'
    if b in('spine03',): return 'spine'
    if b in('spine02','spine01') or b.startswith('breast'): return 'chest'
    if b in('neck01','neck02'): return 'neck'
    return 'head'
def base_weights(names):
    ix={n:i for i,n in enumerate(names)};W=np.zeros((NB,len(names)))
    for b,wl in W0.items():
        for i,w in wl:
            if i<NB: W[i,ix[mapbone(b)]]+=w
    return W/W.sum(1,keepdims=True)
