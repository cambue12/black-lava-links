"""Everything that stands on the course, sculpted and exported to one GLB."""
import sys;sys.path.insert(0,'tools')
from parts import *; from glb import GLB
rng=np.random.default_rng(3);G={}
LEAF=(.52,.66,.72,0);WOOD=(.66,.60,.70,0);ROCKT=(.62,.64,.80,0)
def add(n,ms):
    ms=[m for m in (ms if isinstance(ms,list) else [ms])]
    for m in ms:m.pop('hull',None);m.pop('w',None);m.pop('u',None);m.pop('smooth',None)
    m=join(ms);G[n]=m;print(n,len(m['f']))
def flat(v,f,col,tint,ink=0.,double=True,n=None):
    v=np.array(v,float);f=np.array(f);nn=vnorm(v,f) if n is None else np.tile(n,(len(v),1)).astype(float)
    if double:N=len(v);v=np.r_[v,v];f=np.r_[f,f[:,::-1]+N];nn=np.r_[nn,-nn if n is None else nn]
    return fin(dict(v=v,f=f,n=nn),col,tint,ink)
def tube(P,r,col,tint,sides=7,ink=1.):return fin(lock(np.array(P,float),np.array(r,float),sides),col,tint,ink)
def quadgrid(P,col,tint,ink=0.,close=False,flip=False,th=0.02):return fin(sheet(np.array(P,float),th,close,flip),col,tint,ink)
# ---- coconut palms
def palm(seed,lean):
    r=np.random.default_rng(seed);H=6.6;o=[];u=np.linspace(0,1,9);P=np.stack([lean*u**1.7,0*u+.1*np.sin(u*3),H*u],1);tr=lock(P,np.array([.24,.175,.15,.14,.13,.125,.12,.12,.13]),8);tr=fin(tr,'#8d6a48',WOOD);z=tr['v'][:,2];tr['col']=np.where((np.floor(z/.42)%2<1)[:,None],hexc('#a37c55'),hexc('#7b5a3e'));o.append(tr);top=P[-1]
    for i in range(12):
        a=2*np.pi*i/12+r.uniform(-.15,.15);up=(.95 if i%3==0 else .45 if i%3==1 else .05)+r.uniform(-.1,.1);L=2.9*r.uniform(.88,1.08);n=13;t=np.linspace(0,1,n);d=np.array([np.cos(a),np.sin(a),0]);R=top+d*(L*(t*1.02-.18*t*t*up))[:,None]+np.array([0,0,1.])*((up*1.25*t-(.95+up*1.05)*t**2)*L*.62)[:,None];side=np.array([-np.sin(a),np.cos(a),0]);v=[];f=[];c=[]
        lit=hexc('#8edb45') if i%2 else hexc('#6cc23f');dk=hexc('#3f9a45');w=.62*np.sin(np.pi*np.clip(t*.92+.10,0,1))**.7*L/2.9
        for s in(1,-1):
            for k in range(n-1):
                T=R[k+1]-R[k];T/=np.linalg.norm(T);b0=R[k];b1=R[k]+(R[k+1]-R[k])*.86;tip=R[k]+(R[k+1]-R[k])*1.5+side*s*w[k]*1.0+np.array([0,0,-.34])*w[k]*1.2;q=len(v);v+=[b0,b1,tip];f+=[[q,q+1,q+2] if s>0 else [q,q+2,q+1]];cc=lit if k%2 else lit*.88+dk*.12;c+=[cc*.75+dk*.25,cc,cc]
        m=flat(v,f,'#ffffff',LEAF,0.);cc=np.array(c);m['col']=np.r_[cc,cc*.62+hexc('#1f6b52')*.38];up_=np.array([0,0,1.]);m['n']=m['n']*.55+up_*.75;m['n']/=np.linalg.norm(m['n'],axis=1,keepdims=True);m['ink'][:]=.02;o.append(m);o.append(tube(R[::2],np.linspace(.035,.008,len(R[::2])),'#b9d75a',LEAF,4,0.))
    for i in range(5):
        a=i*1.256;c=top+[np.cos(a)*.2,np.sin(a)*.2,-.18];o.append(fin(part(lambda p:ell(p,c,(.13,.13,.155)),c-.2,c+.2,.03,90),'#6b4a2c',WOOD,.7))
    return o
add('palm0',palm(1,.9));add('palm1',palm(2,-1.5));add('palm2',palm(5,.2))
# ---- lava boulders: hard facets in three flat tones
def rock(seed,sc):
    r=np.random.default_rng(seed);N=[];
    for _ in range(17):n=r.normal(size=3);n/=np.linalg.norm(n);N.append((n,r.uniform(.55,.9)))
    N=[(n*np.array([1,1,1.]),d) for n,d in N]+[(np.array([0,0,-1.]),.25)];sc=np.array(sc,F)
    def f(p):q=p/sc;d=None;
    def f(p):
        q=p/sc;d=np.full(len(p),-9.,F)
        for n,k in N:d=np.maximum(d,q@A(*n)-k)
        return d*float(sc.min())
    v,fc=mesh(f,[-1.3*sc[0],-1.3*sc[1],-.4*sc[2]],[1.3*sc[0],1.3*sc[1],1.3*sc[2]],.11*float(sc.max()));v,fc=simplify(v,fc,110,3);nrm=np.cross(v[fc[:,1]]-v[fc[:,0]],v[fc[:,2]]-v[fc[:,0]]);nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-9;sm=vnorm(v,fc);vi=fc.reshape(-1);m=dict(v=v[vi],f=np.arange(len(vi)).reshape(-1,3),n=np.repeat(nrm,3,0));m=fin(m,'#575769',ROCKT);tone=nrm[:,2]*.7+nrm@np.array([-.4,-.45,0]);c=np.where((tone>.45)[:,None],hexc('#6a6a7e'),np.where((tone>-.05)[:,None],hexc('#4c4c5e'),hexc('#33323f')));m['col']=np.repeat(c,3,0);m['hull']=sm[vi];return m
for i,s in enumerate([(.9,.8,.7),(1.3,.9,.6),(.7,.8,1.05)]):add(f'rock{i}',rock(20+i,s))
# ---- naupaka and bougainvillea
def bush(seed,col,dk,fl=None):
    r=np.random.default_rng(seed);v=[];f=[];c=[];n=[]
    for i in range(95):
        a=r.uniform(0,6.28);e=np.arcsin(r.uniform(.0,1));d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)*.8]);p=d*r.uniform(.55,.82);s=np.cross(d,[0,0,1.]);s/=np.linalg.norm(s)+1e-6;s=s*np.cos(i)+np.cross(d,s)*np.sin(i);L=r.uniform(.22,.36);w=.10;q=len(v);t=np.cross(d,s);v+=[p-s*L*.3,p+t*w+d*.05,p+s*L+d*.08,p-t*w+d*.05];f+=[[q,q+1,q+2],[q,q+2,q+3]];cc=hexc(col)*(r.uniform(.86,1.08)) if r.random()<.65 else hexc(dk);c+=[np.clip(cc,0,1)]*4;n+=[d]*4
    m=flat(v,f,'#ffffff',LEAF,0.);c=np.array(c);m['col']=np.r_[c,c*.8];n=np.array(n);m['n']=np.r_[n,n];m['ink'][:]=.02;o=[m,fin(part(lambda p:ell(p,(0,0,.05),(.62,.62,.50)),[-.8,-.8,-.1],[.8,.8,.8],.08,120),dk,LEAF,.02)]
    if fl:
        v=[];f=[];c=[];n=[]
        for i in range(34):
            a=r.uniform(0,6.28);e=np.arcsin(r.uniform(.1,1));d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)*.8]);p=d*.88;s=np.cross(d,[0,0,1.]);s/=np.linalg.norm(s)+1e-6;t=np.cross(d,s);q=len(v);v+=[p]+[p+(s*np.cos(k*1.257)+t*np.sin(k*1.257))*(.085 if k%1==0 else .05)+d*.03 for k in range(5)];f+=[[q,q+1+k,q+1+(k+1)%5] for k in range(5)];cc=hexc(fl[i%len(fl)]);c+=[cc*.85]+[cc]*5;n+=[d]*6
        m=flat(v,f,'#ffffff',(.70,.6,.82,0),0.);m['col']=np.r_[c,c];n=np.array(n);m['n']=np.r_[n,n];m['ink'][:]=.02;o.append(m)
    return o
add('naupaka',bush(1,'#6fc445','#2f8f4a',['#fffdf8','#fffdf8','#fff3c4']));add('bougain',bush(2,'#58ad43','#2a7f4a',['#ff5c8a','#ff3f77','#ff86a8']))
# ---- animals
def turtle():
    o=[];o.append(fin(part(lambda p:smax(ell(p,(0,0,.12),(.36,.46,.24)),-p[:,2]+.10,.03),[-.5,-.6,0],[.5,.6,.5],.02,420),'#6d7f3f',(.58,.62,.72,.3)));sh=o[0];v=sh['v'];a=np.floor((v[:,0]+9)/.17)+np.floor((v[:,1]+9)/.19);sh['col'][a%2<1]=hexc('#8a9a4d');rim=lambda p:smax(np.abs(ell(p,(0,0,.11),(.39,.50,.10)))-.02,-p[:,2]+.07,.01);o.append(fin(part(rim,[-.5,-.6,0],[.5,.6,.3],.02,300),'#4f5d33',(.58,.62,.72,0)))
    def body(p):
        q=np.c_[np.abs(p[:,0]),p[:,1:]];d=smin(ell(p,(0,-.62,.15),(.11,.15,.095)),cone(p,(0,-.35,.1),(0,-.58,.14),.09,.075),.03);d=smin(d,ell(q,(.42,-.30,.06),(.26,.10,.035),rot('z',-32)),.03);d=smin(d,ell(q,(.30,.42,.05),(.15,.10,.03),rot('z',30)),.03);return np.minimum(d,ell(p,(0,0,.09),(.32,.42,.06)))
    o.append(fin(part(body,[-.8,-.9,0],[.8,.6,.3],.016,520),'#9aa764',(.60,.62,.74,0)))
    for s in(1,-1):o.append(fin(part(lambda p:ell(p,(s*.075,-.69,.18),(.022,.022,.026)),[s*.075-.04,-.73,.14],[s*.075+.04,-.64,.22],.008,40),'#1a141c',(1,1,1,0),0))
    return o
add('turtle',turtle())
def nene():
    o=[];b=lambda p:smin(ell(p,(0,.05,.34),(.15,.26,.15),rot('x',-10)),ell(p,(0,.30,.38),(.06,.12,.04)),.05);o.append(fin(part(b,[-.25,-.35,.1],[.25,.5,.6],.016,380),'#8d7a62',(.62,.60,.72,0)));o[0]['col'][np.floor((o[0]['v'][:,1]*9+o[0]['v'][:,2]*5))%2<1]=hexc('#a8957a')
    o.append(fin(part(lambda p:path(p,[(0,-.14,.42),(0,-.22,.58),(0,-.24,.72)],[.075,.05,.045],.02),[-.15,-.4,.3],[.15,0,.85],.013,220),'#e8d3a0',(.70,.62,.72,0)));o.append(fin(part(lambda p:np.minimum(ell(p,(0,-.27,.77),(.062,.085,.062)),cone(p,(0,-.33,.76),(0,-.42,.74),.026,.012)),[-.12,-.5,.65],[.12,-.1,.88],.011,220),'#26232c',(.6,.6,.75,.2)))
    for s in(1,-1):o.append(tube([(s*.07,.05,.22),(s*.075,.03,.08),(s*.075,.0,.02)],[.02,.016,.02],'#26232c',(.6,.6,.75,0),5));o.append(quadgrid([[(s*.03,-.10,.015),(s*.12,-.10,.015)],[(s*.06,.02,.02),(s*.09,.02,.02)]],'#26232c',(.6,.6,.75,0),.5,flip=s>0))
    return o
add('nene',nene())
def fluke():
    def f(p):q=np.c_[np.abs(p[:,0]),p[:,1:]];d=cone(p,(0,.2,-1.2),(0,0,.9),.42,.12);d=smin(d,ell(q,(.72,.0,1.22),(.85,.09,.30),rot('y',-22)),.12);return smax(d,-ell(p,(0,0,1.62),(.22,.3,.34)),.04)
    return fin(part(f,[-2,-.8,-1.2],[2,.9,2],.06,700),'#3b4a66',(.60,.66,.86,.4))
add('fluke',fluke())
def bird():
    o=[fin(part(lambda p:smin(ell(p,(0,0,0),(.07,.24,.06)),ell(p,(0,-.24,.02),(.05,.07,.05)),.03),[-.15,-.4,-.1],[.15,.35,.12],.018,160),'#fffdf8',WHITE,.6)]
    for s in(1,-1):o.append(quadgrid([[(0,-.10,.03),(s*.32,-.16,.10),(s*.70,.0,.04)],[(0,.10,.03),(s*.30,.03,.10),(s*.68,.06,.04)]],'#fffdf8',WHITE,.5,flip=s>0,th=.015))
    return o
add('bird',bird())
# ---- cart
def cart():
    o=[];cr='#fffaf0';red='#ff5c47'
    body=lambda p:smax(smin(box(p,(0,-.10,.42),(.62,1.08,.16),.10),box(p,(0,-.88,.60),(.58,.30,.24),.16),.10),-box(p,(0,-.16,.75),(.52,.44,.28),.06),.03);o.append(fin(part(body,[-.8,-1.4,.15],[.8,1.2,1.0],.035,900),red,(.66,.56,.72,.5)))
    o.append(fin(part(lambda p:np.minimum(box(p,(0,.24,.70),(.52,.20,.09),.06),box(p,(0,.44,.98),(.52,.07,.26),.06,rot('x',-10))),[-.7,-.1,.5],[.7,.7,1.4],.03,320),cr,WHITE));o.append(fin(part(lambda p:np.minimum(box(p,(0,.80,.72),(.50,.20,.08),.05),box(p,(0,.62,.95),(.50,.06,.22),.05)),[-.7,.4,.5],[.7,1.2,1.3],.03,300),cr,WHITE))
    o.append(fin(part(lambda p:box(p,(0,.12,1.98),(.68,.98,.045),.04)-.02*np.cos(p[:,0]*2),[-.9,-1.1,1.8],[.9,1.3,2.15],.045,260),'#ffd91f',(.72,.62,.66,0)))
    for x in(-.56,.56):
        for y,yy in((-.66,-.50),(1.0,.92)):o.append(tube([(x,y,.62),(x,yy,1.96)],[.028,.028],'#cfd6e2',METAL,6,.8))
    for x in(-.60,.60):
        for y in(-.78,.74):
            w=lambda p:smax(np.sqrt((p[:,1]-y)**2+(p[:,2]-.26)**2)-.26,np.abs(p[:,0]-x)-.10,.03);o.append(fin(part(w,[x-.18,y-.32,-.05],[x+.18,y+.32,.58],.03,260),'#2a2833',(.7,.7,.85,.2)));h=lambda p:smax(np.sqrt((p[:,1]-y)**2+(p[:,2]-.26)**2)-.13,np.abs(p[:,0]-x)-.125,.02);o.append(fin(part(h,[x-.18,y-.2,.08],[x+.18,y+.2,.44],.025,120),cr,WHITE,.5))
    o.append(tube([(.28,-.62,.86),(.28,-.36,1.02)],[.02,.02],'#2a2833',(.7,.7,.85,0),6,.6));t=np.linspace(0,2*np.pi,13);R=rot('x',-55);o.append(tube(np.array([[.28,-.34,1.04]])+np.stack([.15*np.cos(t),.15*np.sin(t),0*t],1)@R.T,np.full(13,.018),'#2a2833',(.7,.7,.85,0),5,.6))
    for x in(-.38,.38):o.append(fin(part(lambda p:ell(p,(x,-1.13,.66),(.10,.05,.08)),[x-.15,-1.25,.5],[x+.15,-1.0,.8],.02,90),'#fff6c4',(.9,.9,1,1),.6))
    return o
add('cart',cart())
# ---- items
c0=lambda p:ell(p,(0,0,0),(.17,.17,.19))+.006*np.sin(p[:,2]*70+p[:,0]*40)
o=[fin(part(c0,[-.25]*3,[.25]*3,.02,260),'#6b4a2c',(.62,.58,.68,.3))]
for a in(0,2.1,4.2):o.append(fin(part(lambda p:ell(p,(.05*np.cos(a),.05*np.sin(a),.175),(.024,.024,.02)),[-.12,-.12,.12],[.12,.12,.24],.01,40),'#2a1a10',(1,1,1,0),0))
add('coconut',o)
t=np.linspace(0,1,34);an=t*4.6*2*np.pi*.62;r=.05+.15*t**1.4;P=np.stack([r*np.cos(an),-.30+.46*t**.9,r*np.sin(an)],1)
sp=lock(P,.035+.13*t**1.25,9);o=[fin(sp,'#ffb08a',(.70,.58,.74,.5))];o[0]['col'][np.repeat(np.arange(34)%4<1,9).tolist()+[0,0]]=hexc('#fff0dc');lip=P[-1];o.append(fin(part(lambda p:smax(np.abs(ell(p,tuple(lip+[0,.05,0]),(.19,.16,.22)))-.018,-(p[:,1]-lip[1]-.0),.01),lip-.3,lip+.35,.018,300),'#ff7fa0',(.72,.58,.76,.3)));add('conch',o)
def peel():
    o=[]
    for i in range(4):
        a=i*np.pi/2+.4;u=np.linspace(0,1,6);w=.10*np.sin(np.pi*(u*.85+.12))+.012;d=np.array([np.cos(a),np.sin(a),0]);s=np.array([-np.sin(a),np.cos(a),0]);C=d*(u*.36)[:,None]+np.array([0,0,1])*(.15*(1-u)**1.5+.03*np.sin(u*6))[:,None];o.append(quadgrid(np.stack([C-s*w[:,None],C+s*w[:,None]],1),'#ffb01f',(.76,.56,.62,.3),1.,th=.022,flip=True))
    o.append(tube([(0,0,.14),(0,.02,.22)],[.03,.02],'#7a5a2a',WOOD,6));return o
add('mango',peel())
o=[fin(part(lambda p:smax(cone(p,(0,0,-.16),(0,0,.04),.05,.13),p[:,2]-.05,.01),[-.2,-.2,-.25],[.2,.2,.12],.018,200),'#fffaf0',WHITE)];d=fin(part(lambda p:smax(ell(p,(0,0,.07),(.165,.165,.17))+.004*np.sin(p[:,0]*90)*np.sin(p[:,1]*90),.04-p[:,2],.01),[-.22,-.22,0],[.22,.22,.28],.016,420),'#ff5c7a',(.78,.66,.86,.6));x=d['v'][:,0];d['col'][x>-.05]=hexc('#ffd91f');d['col'][x>.055]=hexc('#3fb6f0');o.append(d);o.append(tube([(.05,0,.15),(.12,0,.36)],[.012,.012],'#2a9d6a',LEAF,5,.6));add('ice',o)
def board(p):y=p[:,1];w=.27*np.sqrt(np.maximum(0,1-(np.abs(y)/1.02)**2.6));return smax((np.abs(p[:,0])-w)*.8,np.abs(p[:,2]-.10*np.maximum(0,-y-.4)**2)-.035,.02)
b=fin(part(board,[-.35,-1.1,-.1],[.35,1.1,.2],.028,520),'#fffaf0',WHITE);x=b['v'][:,0];b['col'][np.abs(x)<.05]=hexc('#ff5c47');b['col'][(np.abs(x)>.05)&(np.abs(x)<.09)]=hexc('#ffd91f');fnn=lambda p:smax(np.maximum(np.abs(p[:,0])-.012,ell(p,(0,.80,-.06),(.1,.12,.14))),p[:,2],.004);add('board',[b,fin(part(fnn,[-.05,.6,-.22],[.05,1,.02],.014,60),'#1f7fd6',CLOTH,.6)])
s=fin(part(lambda p:smax(ell(p,(0,0,0),(.24,.28,.20)),-p[:,2],.03),[-.35,-.35,-.05],[.35,.35,.28],.018,380),'#3fae6a',(.55,.64,.76,.5));v=s['v'];h=np.minimum(np.abs(((v[:,0]*7+v[:,1]*4)%1)-.5),np.abs(((v[:,0]*7-v[:,1]*4)%1)-.5));s['col'][h<.10]=hexc('#1f7a52');add('shell',[s,fin(part(lambda p:smax(np.abs(ell(p,(0,0,.0),(.265,.305,.06)))-.018,np.abs(p[:,2])-.03,.01),[-.35,-.38,-.06],[.35,.38,.08],.018,240),'#f3e3b0',WHITE)])
fan=[]
for i in range(3):u=np.linspace(0,1,16);a=u*4.2+i*2.09;r=.06+.20*u;fan.append(tube(np.stack([r*np.cos(a),r*np.sin(a),-.05+.12*u],1),.045*np.sin(np.pi*np.clip(u+.08,0,1))+.006,'#eafcff',(.70,.84,.98,.3),6))
add('trade',fan)
bl=fin(rock(41,(.22,.22,.24)),'#383845',ROCKT);lv=[fin(part(lambda p:np.maximum(ell(p,(0,0,.06),(.225,.225,.235)),-ell(p,(0,0,.06),(.1,.1,.1)))+.05*np.maximum(0,np.sin(p[:,0]*22+p[:,2]*9)*np.sin(p[:,1]*20)),[-.3,-.3,-.2],[.3,.3,.35],.018,420),'#ff6a1f',(1,.92,.9,.4))];add('burst',[bl]+lv)
def crate():
    o=[fin(part(lambda p:box(p,(0,0,.34),(.31,.31,.31),.05),[-.4,-.4,0],[.4,.4,.7],.03,200),'#ffcf4a',(.78,.62,.66,.2))];
    for ax in range(2):
        for s in(1,-1):
            for t in(1,-1):
                c=[0,0,.34];c[ax]=s*.315;c[1-ax]=t*.255;h=[.03,.03,.03];h[1-ax]=.05;h[2]=.33;o.append(fin(part(lambda p:box(p,c,h,.015),np.array(c)-.4,np.array(c)+.4,.03,50),'#b9743a',WOOD,.7))
    for z in(.06,.62):o.append(fin(part(lambda p:np.maximum(box(p,(0,0,z),(.34,.34,.05),.015),-box(p,(0,0,z),(.26,.26,.2),.01)),[-.42,-.42,z-.1],[.42,.42,z+.1],.03,160),'#b9743a',WOOD,.7))
    return o
add('crate',crate())
# ---- buildings and gear
def house():
    o=[];w='#fff3dc';o.append(fin(part(lambda p:np.maximum(box(p,(0,0,1.35),(4.0,2.3,1.35),.05),-np.minimum(box(p,(0,-2.3,1.1),(1.1,.5,1.1),.04),np.minimum(box(p,(-2.6,-2.3,1.4),(.75,.4,.65),.04),box(p,(2.6,-2.3,1.4),(.75,.4,.65),.04)))),[-4.3,-2.6,-.1],[4.3,2.6,2.9],.12,700),w,(.70,.66,.84,0)))
    o.append(fin(part(lambda p:np.minimum(box(p,(0,-1.95,1.1),(1.1,.03,1.1),.01),np.minimum(box(p,(-2.6,-2.0,1.4),(.75,.03,.65),.01),box(p,(2.6,-2.0,1.4),(.75,.03,.65),.01))),[-3.6,-2.2,-.1],[3.6,-1.8,2.4],.08,200),'#2f6f8f',(.6,.66,.86,.5),.5))
    def roof(z,sx,sy,h,col):
        g=[[(-sx,-sy,z),(sx,-sy,z),(sx,sy,z),(-sx,sy,z)],[(-sx*.52,-sy*.42,z+h*.6),(sx*.52,-sy*.42,z+h*.6),(sx*.52,sy*.42,z+h*.6),(-sx*.52,sy*.42,z+h*.6)],[(-sx*.40,-.06,z+h),(sx*.40,-.06,z+h),(sx*.40,.06,z+h),(-sx*.40,.06,z+h)]]
        return fin(sheet(np.array(g,float),.22,close=True,flip=False),col,(.62,.56,.70,0))
    o.append(roof(2.62,5.4,3.6,2.1,'#a8623c'));o.append(fin(part(lambda p:box(p,(0,-.2,.02),(4.9,3.3,.12),.04),[-5.1,-3.7,-.2],[5.1,3.3,.2],.12,120),'#c89a63',WOOD))
    for x in(-4.5,-1.6,1.6,4.5):o.append(tube([(x,-3.05,0),(x,-3.05,2.75)],[.11,.10],'#8d5a34',WOOD,7))
    return o
add('house',house())
def gong():
    o=[tube([(-.95,0,0),(-.95,0,2.6)],[.09,.08],'#8d4a2a',WOOD),tube([(.95,0,0),(.95,0,2.6)],[.09,.08],'#8d4a2a',WOOD),tube([(-1.25,0,2.5),(0,0,2.62),(1.25,0,2.5)],[.08,.10,.08],'#a85a34',WOOD)]
    disc=lambda p:smax(np.sqrt(p[:,0]**2+(p[:,2]-1.45)**2)-.78,np.abs(p[:,1]+.05*np.exp(-((p[:,0]**2+(p[:,2]-1.45)**2)/.06)))-.05,.03);d=fin(part(disc,[-.9,-.2,.6],[.9,.2,2.3],.04,520),'#e8b23a',(.74,.58,.62,1.));rr=np.hypot(d['v'][:,0],d['v'][:,2]-1.45);d['col'][(rr>.52)&(rr<.62)]=hexc('#b9782a');o.append(d);return o
add('gong',gong())
def pad():
    g=np.array([[(-1.35,1.5,.02),(1.35,1.5,.02)],[(-1.35,.5,.10),(1.35,.5,.10)],[(-1.35,-.5,.32),(1.35,-.5,.32)],[(-1.35,-1.4,.70),(1.35,-1.4,.70)]],float);o=[fin(sheet(g,.12,flip=True),'#c4824a',WOOD)]
    for y,z in((.7,.15),(-.1,.27),(-.9,.52)):v=[(-.75,y+.32,z+.03),(0,y-.28,z+.19),(.75,y+.32,z+.03),(.75,y+.05,z+.09),(0,y-.55,z+.27),(-.75,y+.05,z+.09)];o.append(flat(v,[[0,1,4],[0,4,5],[1,2,3],[1,3,4]],'#ffd91f',(.9,.8,.8,0),0.,True,(0,0,1)))
    for x in(-1.2,1.2):o.append(tube([(x,-1.2,-.1),(x,-1.25,.62)],[.09,.09],'#8d5a34',WOOD,6))
    return o
add('pad',pad())
o=[]
for i in range(9):a=i*.698;q=rock(60+i,(.42,.42,.40+.12*(i%3)));q['v']=q['v']+[1.35*np.cos(a),1.35*np.sin(a),0];o.append(q)
for q in o:q.pop('hull',None)
add('vent',o)
add('sprinkler',[tube([(0,0,0),(0,0,.32)],[.05,.04],'#2a2833',METAL,6),tube([(-.12,0,.33),(.12,0,.36)],[.03,.03],'#cfd6e2',METAL,6)])
add('marker',[fin(part(lambda p:smax(ell(p,(0,0,.10),(.13,.13,.13)),-p[:,2],.02),[-.2,-.2,-.03],[.2,.2,.28],.02,120),'#ffd91f',(.78,.66,.72,.5))])
def stand():
    o=[fin(part(lambda p:np.maximum(box(p,(0,0,.55),(1.3,.5,.55),.04),-box(p,(0,.3,.8),(1.2,.5,.6),.03)),[-1.4,-.6,-.05],[1.4,.6,1.2],.06,260),'#3bb0a4',(.6,.66,.82,0)),fin(part(lambda p:box(p,(0,-.05,1.14),(1.42,.62,.05),.02),[-1.5,-.8,1],[1.5,.7,1.3],.05,120),'#c89a63',WOOD)]
    for x in(-1.25,1.25):
        for y in(-.45,.45):o.append(tube([(x,y,1.1),(x,y,2.4)],[.05,.05],'#8d5a34',WOOD,6))
    n=9
    for k in range(n-1):
        x0=-1.6+3.2*k/(n-1);x1=x0+3.2/(n-1);o.append(quadgrid([[(x0,-.95,2.28),(x1,-.95,2.28)],[(x0,0,2.72),(x1,0,2.72)],[(x0,.95,2.28),(x1,.95,2.28)]],'#ff5c47' if k%2 else '#fffaf0',(.72,.62,.78,0),.8,th=.05))
    return o
add('stand',stand())
def bagm():
    o=[fin(part(lambda p:smax(cone(p,(0,0,.12),(0,0,.86),.17,.19),np.maximum(.03-p[:,2],p[:,2]-.88),.03),[-.3,-.3,0],[.3,.3,1],.025,300),'#27b3aa',(.58,.64,.80,.2)),fin(part(lambda p:smax(np.abs(np.sqrt(p[:,0]**2+p[:,1]**2)-.19)-.03,np.abs(p[:,2]-.88)-.05,.02),[-.3,-.3,.78],[.3,.3,1],.02,200),'#fffdf8',WHITE),fin(part(lambda p:box(p,(0,-.20,.42),(.12,.07,.22),.05),[-.2,-.35,.1],[.2,-.05,.75],.022,140),'#1f9c94',(.58,.64,.80,0))]
    for i,(x,y,c) in enumerate([(-.07,.02,'#ff5c97'),(.07,.05,'#ff5c97'),(0,-.07,'#cfd6e2'),(.09,-.05,'#cfd6e2')]):o.append(tube([(x,y,.8),(x*1.4,y*1.3,1.12)],[.014,.014],'#cfd6e2',METAL,5,.6));o.append(fin(part(lambda p:ell(p,(x*1.5,y*1.4-.03,1.15),(.05,.075,.045)),[x*1.5-.1,y*1.4-.15,1.05],[x*1.5+.1,y*1.4+.08,1.25],.018,80),c,METAL,.8))
    return o
add('bag',bagm())
g=GLB();g.material('plain');ks=[]
for k,m in G.items():
    m.pop('hull',None);i=g.mesh(k,m,0,False);ks.append(g.node(name=k,mesh=i))
g.roots=[g.node(name='props',children=ks)];g.save('public/models/props.glb');print('total',sum(len(m['f']) for m in G.values()))
