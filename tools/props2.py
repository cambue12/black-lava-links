"""Props for the four extra courses, new course gadgets and new items. -> public/models/props2.glb"""
import sys;sys.path.insert(0,'tools')
import io,contextlib
src=open('tools/props.py').read();cut=src.index('# ---- coconut palms');exec(src[:cut]);r0=src.index('def rock(seed,sc):');exec(src[r0:src.index("for i,s in enumerate([(.9,.8,.7)")]);b0=src.index('def bush(');exec(src[b0:src.index("add('naupaka'")])
G.clear();GLOW=(1,1,1,0);ICE=(.66,.78,.98,.5);SNOW=(.72,.80,.98,0);IRON=(.62,.64,.82,.5);RED=(.66,.50,.62,0)
sph=lambda c,r,col,tint=WHITE,h=.03,n=160,ink=1.,R=None:fin(part(lambda p:ell(p,c,r,R),np.array(c)-np.array(r)*1.25-.02,np.array(c)+np.array(r)*1.25+.02,h,n),col,tint,ink)
bx=lambda c,h,r,col,tint=WHITE,v=.05,n=120,ink=1.,R=None:fin(part(lambda p:box(p,c,h,r,R),np.array(c)-np.linalg.norm(h)-.06,np.array(c)+np.linalg.norm(h)+.06,v,n),col,tint,ink)
def recol(m,f):m['col']=np.array([f(c) for c in m['col']]);return m
# ---- snow
def pine(seed,H,snow=.5):
    r=np.random.default_rng(seed);o=[tube([(0,0,0),(0,0,H*.30)],[.17,.13],'#6b4a34',WOOD,8)];n=5
    for i in range(n):
        u=i/(n-1);z0=H*(.16+.66*u**.92);R=H*(.27-.205*u);h=H*(.30-.07*u);k=13;v=[(0,0,z0+h)];f=[];c=[hexc('#ffffff')]
        for ring,(rr,zz) in enumerate([(.45,.52),(1.,0.),(.80,.03)]):
            for j in range(k*2):a=np.pi*j/k+i*.4;s=rr*R*(1+(.13 if j%2 else -.10)*(ring>0)+r.uniform(-.03,.03));v.append((np.cos(a)*s,np.sin(a)*s,z0+h*zz-(.10*H*.12 if j%2 and ring else 0)));g=hexc('#2f8f6a') if ring else hexc('#e9f6ff');c.append(g if ring==1 else hexc('#1f6b58') if ring==2 else (hexc('#f7fcff') if r.random()<.5+snow*.5 else hexc('#4fb084')))
        m=k*2
        for j in range(m):a=1+j;b=1+(j+1)%m;f+=[[0,a,b],[a,a+m,b],[b,a+m,b+m],[a+m,a+2*m,b+m],[b+m,a+2*m,b+2*m]]
        q=dict(v=np.array(v,float),f=np.array(f));q['n']=vnorm(q['v'],q['f']);q=fin(q,'#ffffff',(.56,.70,.86,0),1.);q['col']=np.array(c);o.append(q)
    o.append(sph((0,0,H*.985),(.09,.09,.16),'#ffffff',SNOW,.03,60));return o
add('pine0',pine(1,6.4));add('pine1',pine(4,5.2,.9));add('pine2',pine(9,7.4,.2))
for i,s in enumerate([(.9,.8,.8),(1.3,.9,.6),(.6,.7,1.25)]):
    m=rock(70+i,s);t=m['col'][:,0];m['col']=np.where((t>.38)[:,None],hexc('#e8fbff'),np.where((t>.25)[:,None],hexc('#9fdcf5'),hexc('#5aa9dd')));m=fin(m,'#ffffff',ICE) if False else m;m['tint'][:]=ICE;add(f'ice{i}',m)
o=[sph((0,0,.42),(.50,.50,.46),'#fbfeff',SNOW,.05,260),sph((0,0,1.02),(.36,.36,.34),'#fbfeff',SNOW,.04,220),sph((0,0,1.50),(.26,.26,.25),'#fbfeff',SNOW,.035,200),tube([(0,-.24,1.5),(0,-.52,1.47)],[.045,.008],'#ff8a1f',(.8,.6,.6,0),6),bx((0,0,1.76),(.24,.24,.02),.01,'#26232c',IRON,.03,90),bx((0,0,1.90),(.16,.16,.14),.03,'#26232c',IRON,.03,120),bx((0,0,1.80),(.168,.168,.035),.01,'#ff5c47',WHITE,.03,90)]
for x in(-.09,.09):o.append(sph((x,-.225,1.57),(.032,.02,.036),'#1a141c',GLOW,.01,40,0))
for z in(.95,1.1):o.append(sph((0,-.34,z),(.035,.02,.035),'#1a141c',GLOW,.012,40,0))
for s in(1,-1):o.append(tube([(s*.3,0,1.1),(s*.62,-.05,1.32),(s*.74,-.12,1.5)],[.03,.022,.012],'#6b4a34',WOOD,5))
o.append(tube(np.stack([.30*np.cos(np.linspace(0,6.3,14)),.30*np.sin(np.linspace(0,6.3,14)),np.full(14,1.27)],1),np.full(14,.06),'#2fa9e0',(.6,.7,.86,0),6));o.append(tube([(.1,-.3,1.26),(.16,-.38,1.0),(.17,-.37,.86)],[.07,.06,.055],'#2fa9e0',(.6,.7,.86,0),6));add('snowman',o)
def penguin():
    o=[fin(part(lambda p:smin(ell(p,(0,0,.30),(.19,.17,.29)),ell(p,(0,-.02,.62),(.135,.13,.13)),.07),[-.3,-.3,-.05],[.3,.3,.85],.02,460),'#2b3350',(.58,.62,.86,.4))];v=o[0]['v'];w=(v[:,1]<-.02)&(np.abs(v[:,0])<.135-.0*v[:,2])&(v[:,2]<.50)|((v[:,1]<-.07)&(v[:,2]>.50)&(v[:,2]<.66)&(np.abs(v[:,0])>.012)&(np.abs(v[:,0])<.10));o[0]['col'][w]=hexc('#fffdf8')
    o.append(tube([(0,-.12,.61),(0,-.23,.585)],[.045,.008],'#ff9a1f',(.8,.62,.6,0),6))
    for s in(1,-1):o+= [sph((s*.055,-.135,.65),(.02,.012,.024),'#1a141c',GLOW,.008,40,0),fin(part(lambda p:ell(p,(s*.205,.0,.32),(.035,.085,.18),rot('y',s*16)),[s*.205-.14,-.14,.08],[s*.205+.14,.14,.55],.018,120),'#2b3350',(.58,.62,.86,0)),sph((s*.08,-.07,.02),(.07,.11,.028),'#ff9a1f',(.8,.62,.6,0),.018,90)]
    return o
add('penguin',penguin())
def cabin():
    o=[]
    for z in np.arange(.18,2.5,.34):
        for y in(-2.1,2.1):o.append(tube([(-3.5,y,z),(3.5,y,z)],[.19,.19],'#9a6238' if int(z*3)%2 else '#8a5530',WOOD,7,.6))
        for x in(-3.2,3.2):o.append(tube([(x,-2.4,z+.12),(x,2.4,z+.12)],[.18,.18],'#90593a',WOOD,7,.6))
    o.append(bx((0,-2.32,.95),(.62,.06,.95),.04,'#c8462f',(.66,.56,.72,0),.08,120))
    for x in(-2,2):o+= [bx((x,-2.32,1.35),(.6,.05,.5),.03,'#ffe08a',GLOW,.08,100),tube([(x,-2.40,.88),(x,-2.40,1.82)],[.04,.04],'#6b4a34',WOOD,5,.5),tube([(x-.58,-2.40,1.35),(x+.58,-2.40,1.35)],[.04,.04],'#6b4a34',WOOD,5,.5)]
    for s in(1,-1):
        g=np.array([[(-4.1,s*3.1,2.15),(4.1,s*3.1,2.15)],[(-4.1,0,4.6),(4.1,0,4.6)]],float);o.append(fin(sheet(g,.34,flip=s>0),'#fbfeff',SNOW))
    for x in(-3.45,3.45):o.append(flat([(x,-2.6,2.5),(x,2.6,2.5),(x,0,4.4)],[[0,1,2]],'#90593a',WOOD))
    o+= [bx((2.2,.9,4.2),(.36,.36,.9),.05,'#8b8b9e',ROCKT,.1,120),bx((2.2,.9,5.12),(.42,.42,.09),.05,'#fbfeff',SNOW,.06,90)];return o
add('cabin',cabin())
# ---- desert
def cactus(seed,H,arms):
    r=np.random.default_rng(seed);o=[]
    def limb(P,R):
        m=lock(np.array(P,float),np.array(R,float),14);q=fin(m,'#4fa866',(.52,.66,.76,0));n=len(P);k=len(q['v']);idx=np.arange(k)%14;q['col'][idx%2==0]=hexc('#3b8a58');o.append(q)
    limb([(0,0,-.1),(0,0,H*.5),(0,0,H*.94),(0,0,H*1.0)],[.30,.31,.27,.10])
    for a,z,l in arms:
        d=np.array([np.cos(a),np.sin(a),0]);limb([d*.15+[0,0,z],d*.62+[0,0,z+.02],d*.82+[0,0,z+.28],d*.84+[0,0,z+l*.9],d*.84+[0,0,z+l]],[.17,.19,.20,.18,.07])
        if r.random()<.8:o.append(sph(tuple(d*.84+[0,0,z+l+.05]),(.11,.11,.08),'#ff6fa3',(.76,.6,.8,.3),.03,70))
    o.append(sph((0,0,H+.05),(.14,.14,.10),'#ff6fa3',(.76,.6,.8,.3),.03,80));return o
add('cactus0',cactus(1,4.2,[(0,1.5,1.5),(3.0,2.1,1.2)]));add('cactus1',cactus(2,3.2,[(.6,1.1,1.1)]));add('cactus2',cactus(5,5.0,[(.2,1.8,1.7),(2.9,1.4,1.2),(1.7,2.6,1.1)]))
o=[]
for x,y,z,s in((0,0,.32,1),(.34,.05,.55,.7),(-.30,.1,.52,.75),(.05,-.1,.80,.65)):m=fin(part(lambda p:ell(p,(x,y,z),(.27*s,.10*s,.32*s),rot('y',x*60)),[x-.4,y-.3,z-.4],[x+.4,y+.3,z+.4],.035,150),'#5fb46a',(.54,.68,.76,0));o.append(m);o.append(sph((x*1.2,y-.02,z+.31*s),(.06,.06,.05),'#ffd23f',(.8,.7,.7,.3),.02,50))
add('pear',o)
for i,s in enumerate([(.9,.8,.9),(1.4,1.0,.6),(.7,.8,1.5)]):
    m=rock(90+i,s);z=m['v'][:,2];t=m['col'][:,0];band=(np.floor(z*5.5)%2<1);a=np.where(band[:,None],hexc('#e0703f'),hexc('#c9552f'));m['col']=np.where((t>.38)[:,None],a*1.06,np.where((t>.25)[:,None],a*.86,a*.62)).clip(0,1);m['tint'][:]=RED;add(f'red{i}',m)
def tumble():
    r=np.random.default_rng(2);o=[]
    for i in range(15):
        a=r.uniform(0,6.28,3);t=np.linspace(0,6.28,15);R=rot('x',np.degrees(a[0]))@rot('y',np.degrees(a[1]))@rot('z',np.degrees(a[2]));q=r.uniform(.30,.46);P=np.stack([q*np.cos(t),q*np.sin(t),.06*np.sin(t*3+i)],1)@R.T;o.append(tube(P,np.full(15,.018),'#c79a55' if i%2 else '#a87a3f',WOOD,4,.5))
    return o
add('tumble',tumble())
def adobe():
    w='#f2c48f';o=[bx((0,0,1.4),(3.6,2.2,1.4),.35,w,(.72,.58,.70,0),.14,320),bx((-1.6,.4,3.2),(1.7,1.5,.75),.3,'#eab57c',(.72,.58,.70,0),.12,220),bx((0,-2.22,.95),(.6,.08,.95),.05,'#2f9c95',(.6,.7,.8,0),.08,100)]
    for x in(-2.2,2.2):o.append(bx((x,-2.2,1.5),(.5,.08,.45),.05,'#2f6f8f',(.6,.7,.86,.4),.07,90))
    for x in np.arange(-3,3.1,1):o.append(tube([(x,-2.75,2.5),(x,2.6,2.5)],[.10,.10],'#8a5530',WOOD,6,.7))
    for k in range(6):o.append(bx((3.2+.0*k,-1.6+k*.001,.0),(.01,.01,.01),.0,'#000000',WHITE,.02,10)) if False else None
    o.append(tube([(3.9,-1.2,0),(3.75,-.4,3.1)],[.05,.05],'#8a5530',WOOD,5));o.append(tube([(3.9,-1.8,0),(3.75,-1.0,3.1)],[.05,.05],'#8a5530',WOOD,5))
    for q in np.linspace(.15,.9,6):a=np.array([3.9,-1.2,0])*(1-q)+np.array([3.75,-.4,3.1])*q;b=a+[0,-.6,0];o.append(tube([a,b],[.035,.035],'#8a5530',WOOD,5,.6))
    return o
add('adobe',adobe())
# ---- neon city
def tower(seed,w,d,h,col,win):
    r=np.random.default_rng(seed);v=[];f=[];c=[];n=[];t=[]
    def quad(P,N,cc,tt):q=len(v);v.extend(P);f.extend([[q,q+1,q+2],[q,q+2,q+3]]);c.extend([hexc(cc)]*4);n.extend([N]*4);t.extend([tt]*4)
    S=[((1,0),(0,-1)),((0,1),(1,0)),((-1,0),(0,1)),((0,-1),(-1,0))]
    for (ux,uy),(nx,ny) in S:
        L=w if ux else d;D=d if ux else w;P=lambda s,z,e=0:(nx*(D+e)+ux*s,ny*(D+e)+uy*s,z);quad([P(-L,0),P(L,0),P(L,h),P(-L,h)],(nx,ny,0),col,(.7,.7,.9,0));nc=max(2,int(L*2/1.1));nr=int(h/1.25)
        for i in range(nc):
            for j in range(nr):
                if r.random()<.42:continue
                s0=-L+2*L*(i+.22)/nc;s1=-L+2*L*(i+.78)/nc;z0=.5+j*1.25;quad([P(s0,z0,.03),P(s1,z0,.03),P(s1,z0+.62,.03),P(s0,z0+.62,.03)],(nx,ny,0),win[int(r.integers(len(win)))],GLOW)
        quad([P(-L,h-.16,.06),P(L,h-.16,.06),P(L,h,.06),P(-L,h,.06)],(nx,ny,0),win[0],GLOW)
    quad([(-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h)],(0,0,1),'#2a2450',(.7,.7,.9,0));m=dict(v=np.array(v,float),f=np.array(f),n=np.array(n,float));m=fin(m,'#ffffff',WHITE,0.);m['col']=np.array(c);m['tint']=np.array(t,float);m['ink'][:]=.0;return m
add('tower0',tower(1,3,2.6,17,'#231d4d',['#ff4fd8','#ffd23f','#7df9ff']));add('tower1',tower(2,2.4,2.4,25,'#1b2458',['#29e7ff','#b388ff','#ffffff']));add('tower2',tower(3,4.2,2.8,11,'#2c1a4a',['#ffb13b','#ff4fd8','#29e7ff']))
def npalm(col,col2):
    o=[];u=np.linspace(0,1,7);P=np.stack([.35*u**2,0*u,5.2*u],1);o.append(tube(P,np.linspace(.12,.08,7),'#ffd23f',GLOW,6,.6))
    for i in range(9):a=i*.698;t=np.linspace(0,1,7);d=np.array([np.cos(a),np.sin(a),0]);R=P[-1]+d*(2.1*t)[:,None]+np.array([0,0,1])*(.9*t-1.7*t*t)[:,None];o.append(tube(R,np.linspace(.07,.03,7),col if i%2 else col2,GLOW,5,.8))
    return o
add('npalm0',npalm('#ff4fd8','#ff8ae6'));add('npalm1',npalm('#29e7ff','#8df5ff'));add('npalm2',npalm('#7dff8a','#c8ffcf'))
o=[bx((0,0,1.0),(.45,.42,1.0),.05,'#3a2a78',IRON,.07,160),bx((0,-.40,1.35),(.34,.06,.30),.02,'#29e7ff',GLOW,.05,80),bx((0,-.46,.86),(.38,.16,.05),.02,'#ff4fd8',GLOW,.05,80),bx((0,-.38,1.84),(.40,.08,.13),.02,'#ffd23f',GLOW,.05,80),tube([(-.12,-.52,.9),(-.12,-.55,1.05)],[.02,.02],'#cfd6e2',METAL,5,.5),sph((-.12,-.55,1.08),(.05,.05,.05),'#ff5c47',GLOW,.02,50)];add('arcade',o)
o=[sph((0,0,0),(.32,.32,.14),'#e9e6ff',IRON,.035,200),sph((0,-.24,-.02),(.11,.09,.08),'#29e7ff',GLOW,.025,80)]
for sx in(1,-1):
    for sy in(1,-1):o+= [tube([(sx*.18,sy*.18,.02),(sx*.46,sy*.46,.08)],[.035,.03],'#4b4580',IRON,5),bx((sx*.46,sy*.46,.14),(.24,.035,.012),.01,'#ff4fd8',GLOW,.03,60,.6,rot('z',35*sx*sy))]
add('drone',o)
# ---- sky islands
def crystal(seed,cols):
    r=np.random.default_rng(seed);o=[]
    for i in range(5):
        a=i*1.3+seed;h=r.uniform(.8,2.0)*(1.5 if i==0 else 1);w=r.uniform(.16,.28)*(1.4 if i==0 else 1);d=np.array([np.cos(a),np.sin(a),0])*(0 if i==0 else .38);lean=d*.55;k=6;v=[];f=[];c=[]
        A=[d+np.array([np.cos(q)*w,np.sin(q)*w,0]) for q in np.arange(k)*1.0472];B=[p+lean*.8+[0,0,h*.72] for p in A];T=d+lean+[0,0,h]
        for j in range(k):
            q=len(v);v+=[A[j],A[(j+1)%k],B[(j+1)%k],B[j]];f+=[[q,q+1,q+2],[q,q+2,q+3]];cc=hexc(cols[j%3]);c+=[cc*.9,cc*.9,cc,cc];q=len(v);v+=[B[j],B[(j+1)%k],T];f+=[[q,q+1,q+2]];c+=[np.minimum(cc*1.18,1)]*3
        v=np.array(v);f=np.array(f);nn=np.zeros_like(v);fn_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);fn_/=np.linalg.norm(fn_,axis=1,keepdims=True)
        for q,t in enumerate(f):nn[t]=fn_[q]
        m=fin(dict(v=v,f=f,n=nn),'#ffffff',(.72,.70,.95,.8));m['col']=np.array(c);o.append(m)
    return o
add('crystal0',crystal(1,['#ff9be0','#ffc4ee','#c98bff']));add('crystal1',crystal(2,['#8fe8ff','#c9f6ff','#7ab4ff']))
def stree(seed,cols):
    r=np.random.default_rng(seed);o=[tube([(0,0,0),(.12,0,.9),(-.05,.05,1.9),(.1,0,2.8)],[.22,.16,.13,.10],'#a07a5a',WOOD,7)]
    for i in range(6):a=i*1.05;R=0 if i==5 else .95;z=3.5 if i==5 else 2.9+r.uniform(-.2,.25);s=1.15 if i==5 else r.uniform(.78,.98);o.append(fin(part(lambda p:ell(p,(np.cos(a)*R,np.sin(a)*R,z),(s,s,s*.74))+.05*np.sin(p[:,0]*6)*np.sin(p[:,1]*6+z)*np.sin(p[:,2]*6),[np.cos(a)*R-1.5,np.sin(a)*R-1.5,z-1.3],[np.cos(a)*R+1.5,np.sin(a)*R+1.5,z+1.3],.13,190),cols[i%len(cols)],(.70,.62,.88,0)))
    return o
add('sakura0',stree(1,['#ffb3dc','#ff9acb','#ffcbe8']));add('sakura1',stree(3,['#ffc9ea','#ffa8d6']));add('sakura2',stree(7,['#d9b3ff','#c79bff','#ead0ff']))
def whale():
    def f(p):
        q=np.c_[np.abs(p[:,0]),p[:,1:]];d=ell(p,(0,-.4,0),(1.25,2.7,1.05));d=smin(d,cone(p,(0,1.6,.1),(0,4.2,.7),.62,.16),.5);d=smin(d,ell(q,(.95,4.5,.85),(1.0,.48,.10),rot('z',-22)),.16);return smin(d,ell(q,(1.75,-.2,-.55),(1.15,.45,.10),rot('z',28)@rot('y',22)),.18)
    m=fin(part(f,[-3.4,-3.6,-1.9],[3.4,5.6,1.9],.13,1700),'#6f8fe8',(.66,.70,.95,.3));v=m['v'];b=(v[:,2]<-.25+.05*np.sin(v[:,1]*3))&(v[:,1]<2.2)&(np.abs(v[:,0])<1.25);m['col'][b]=hexc('#eef4ff');m['col'][b&(np.floor(v[:,0]*4.5)%2<1)&(v[:,1]<.8)]=hexc('#cddcff');o=[m]
    for s in(1,-1):o.append(sph((s*1.10,-1.75,-.05),(.07,.12,.12),'#1a141c',GLOW,.03,50,0))
    return o
add('whale',whale())
o=[]
for x,y,z,s in((0,0,.20,1.),(.75,.1,.14,.72),(-.78,-.05,.15,.75),(.3,.55,.12,.6),(-.35,-.55,.12,.62),(.35,-.5,.13,.6),(-.3,.5,.13,.62)):o.append(sph((x,y,z),(.72*s,.72*s,.40*s),'#ffffff',(.80,.84,1.,0),.09,170))
add('puff',o)
def balloon():
    o=[];k=16;u=np.linspace(0,1,10);cols=['#ff5c97','#fffaf0','#ffd23f','#fffaf0'];R=2.6*np.sin(np.pi*np.clip(u*.90+.02,0,1))**.75*(1-.28*(1-u)**2);Z=3.2+5.2*u
    for j in range(k):
        a0=2*np.pi*j/k;a1=2*np.pi*(j+1)/k;v=[];f=[]
        for i in range(10):v+=[(R[i]*np.cos(a0),R[i]*np.sin(a0),Z[i]),(R[i]*np.cos(a1),R[i]*np.sin(a1),Z[i])]
        for i in range(9):q=i*2;f+=[[q,q+1,q+3],[q,q+3,q+2]]
        n=np.array([(np.cos((a0+a1)/2)*np.sin(np.pi*min(1,.15+t*.9)),np.sin((a0+a1)/2)*np.sin(np.pi*min(1,.15+t*.9)),-np.cos(np.pi*(.1+t*.9))) for t in u for _ in(0,1)]);o.append(fin(dict(v=np.array(v,float),f=np.array(f),n=n),cols[j%4],(.70,.66,.90,0),1.))
    o.append(bx((0,0,.55),(.55,.55,.42),.08,'#b9743a',WOOD,.09,140))
    for x in(-.5,.5):
        for y in(-.5,.5):o.append(tube([(x,y,.9),(x*1.0,y*1.0,3.3)],[.03,.03],'#6b4a34',WOOD,4,.6))
    return o
add('balloon',balloon())
# ---- gadgets
def mill():
    o=[fin(part(lambda p:smax(cone(p,(0,0,0),(0,0,3.6),1.05,.62),np.maximum(-p[:,2],p[:,2]-3.7),.04),[-1.4,-1.4,-.1],[1.4,1.4,4],.12,300),'#fffaf0',WHITE),fin(part(lambda p:smax(cone(p,(0,0,3.6),(0,0,4.9),.86,.05),3.62-p[:,2],.03),[-1.1,-1.1,3.5],[1.1,1.1,5.2],.10,200),'#ff5c47',(.68,.56,.74,0)),bx((0,-.92,.62),(.34,.12,.62),.05,'#2f6f8f',(.6,.7,.86,.3),.07,90),sph((0,-.86,2.2),(.24,.10,.24),'#ffe08a',GLOW,.05,80),tube([(0,-.4,3.35),(0,-1.25,3.35)],[.12,.12],'#6b4a34',WOOD,7)]
    return o
add('mill',mill())
def blades():
    o=[sph((0,0,0),(.22,.14,.22),'#ffd91f',(.8,.7,.7,.3),.05,90)]
    for i in range(4):
        R=rot('y',90*i);P=lambda x,z:R@np.array([x,0,z]);o.append(tube([P(0,.1),P(0,2.9)],[.07,.05],'#8d5a34',WOOD,5));v=[P(.06,.7),P(.62,.7),P(.55,2.85),P(.06,2.85)];o.append(fin(sheet(np.array([[v[0],v[1]],[v[3],v[2]]],float),.05),'#ff5c47' if i%2 else '#fffaf0',(.72,.62,.78,0),.8))
    return o
add('blades',blades())
def cannon():
    a=np.radians(42);d=np.array([0,-np.cos(a),np.sin(a)]);b=np.array([0,.55,.55]);o=[fin(part(lambda p:np.maximum(cone(p,tuple(b),tuple(b+d*2.0),.50,.46),-cone(p,tuple(b+d*.9),tuple(b+d*2.9),.34,.36)),[-.8,-1.7,-.1],[.8,1.3,2.6],.075,460),'#2f3a5c',IRON),fin(part(lambda p:smax(np.abs(cone(p,tuple(b+d*1.86),tuple(b+d*2.02),.50,.50))-.07,np.abs((p-(b+d*1.94))@d)-.12,.03),[-.9,-1.9,1.1],[.9,.2,2.7],.06,220),'#ffd23f',(.8,.68,.66,.6)),sph(tuple(b-d*.50),(.17,.17,.17),'#ffd23f',(.8,.68,.66,.6),.05,80)]
    for x in(-.62,.62):o+= [fin(part(lambda p:smax(np.abs(np.sqrt((p[:,1]-.35)**2+(p[:,2]-.55)**2)-.48)-.075,np.abs(p[:,0]-x)-.09,.03),[x-.2,-.35,-.1],[x+.2,1.05,1.2],.06,240),'#c8462f',(.66,.56,.72,0))]+[tube([(x,.35,.55),(x,.35+.45*np.cos(q),.55+.45*np.sin(q))],[.045,.045],'#c8462f',(.66,.56,.72,0),5,.6) for q in np.arange(6)*1.047]
    return o
add('cannon',cannon())
t=np.linspace(0,2*np.pi,31);o=[tube(np.stack([1.15*np.cos(t),0*t,1.25+1.25*np.sin(t)],1),np.full(31,.15),'#fffaf0',WHITE,8)]
for i in range(8):q=i*np.pi/4;o.append(sph((1.15*np.cos(q),-.10,1.25+1.25*np.sin(q)),(.13,.12,.13),'#ffd23f',(.85,.75,.7,.5),.04,60))
o.append(bx((0,.0,.02),(1.0,.4,.10),.05,'#8b8b9e',ROCKT,.09,100));add('portal',o)
o=[tube([(0,0,-.05),(0,0,.40)],[.52,.42],'#fff3dc',WHITE,12),fin(part(lambda p:smax(ell(p,(0,0,.34),(1.25,1.25,.52)),.34-p[:,2],.06),[-1.5,-1.5,.2],[1.5,1.5,1.0],.08,460),'#ff5c97',(.72,.60,.84,.5))]
for i in range(7):q=i*.9;R=.0 if i==0 else .78;o.append(sph((R*np.cos(q),R*np.sin(q),.80 if i==0 else .66),(.20,.20,.075),'#fffaf0',WHITE,.04,70,.6))
add('bounce',o)
# ---- items
o=[]
for x in(-.12,.12):o+= [tube([(x,0,-.16),(x,0,.14)],[.085,.085],'#ff5c47',(.68,.56,.72,.6),10),sph((x,0,.16),(.085,.085,.09),'#fffaf0',WHITE,.025,80),tube([(x,0,-.15),(x,0,-.25)],[.04,.075],'#3a3a4c',IRON,8),sph((x,0,-.32),(.05,.05,.10),'#ffb13b',GLOW,.02,60)]
o.append(bx((0,.05,.0),(.10,.04,.12),.02,'#3a3a4c',IRON,.03,80));add('jet',o)
t=np.linspace(np.pi,2*np.pi,13);P=np.stack([.16*np.cos(t),0*t,.16*np.sin(t)+.02],1);P=np.r_[[[-.16,0,.22]],P,[[.16,0,.22]]];o=[tube(P,np.full(15,.062),'#ff4a3d',(.68,.54,.72,.6),9)]
for x in(-.16,.16):o.append(tube([(x,0,.17),(x,0,.27)],[.066,.066],'#e9eef6',METAL,9))
add('magnet',o)
o=[bx((0,0,0),(.19,.19,.19),.04,'#9fe0fb',ICE,.03,220),sph((-.05,-.17,.07),(.045,.03,.07),'#ffffff',GLOW,.02,50,0)];o.append(sph((.03,-.02,.19),(.16,.15,.05),'#fbfeff',SNOW,.03,90));add('freeze',o)
o=[]
for s,col in((1,'#2fbf71'),(-1,'#ff8a1f')):
    t=np.linspace(.35,2.75,12)+(0 if s>0 else np.pi);P=np.stack([.21*np.cos(t),0*t,.21*np.sin(t)],1);o.append(tube(P,np.full(12,.045),col,(.66,.66,.82,.4),7));e=P[-1];d=P[-1]-P[-3];d/=np.linalg.norm(d);o.append(tube([e-d*.01,e+d*.15],[.105,.006],col,(.66,.66,.82,.4),8))
add('swap',o)
g=GLB();g.material('plain');ks=[]
for k,m in G.items():m.pop('hull',None);i=g.mesh(k,m,0,False);ks.append(g.node(name=k,mesh=i))
g.roots=[g.node(name='props',children=ks)];g.save('public/models/props2.glb');print('total',sum(len(m['f']) for m in G.values()))
