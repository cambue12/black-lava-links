"""Drawn-in-3D face: every feature is a small mesh laid on the head surface, and every expression moves the same vertices."""
from sculpt import *
def hexc(h): h=h.lstrip('#');return np.array([int(h[i:i+2],16) for i in(0,2,4)])/255
INKC=hexc('#1a141c')
D=dict(ut=.90,rx=.049,rz=.068,top=9.,bot=-9.,tilt=0.,arc=None,sl=0.,arcw=0.,ix=.006,iz=-.002,ir=.0412,pup=.5,bz=0.,ba=0.,bi=0.,      # eyes and brows
       mw=.045,mz=0.,sm=.016,op=0.,wob=0.,sk=0.,round=0.,teeth=1.,dizzy=0.,cheek=0.)
EX={'neutral':{},
 'blink':dict(arc=-.012,arcw=.052),
 'smile':dict(sm=.024,mw=.064,op=.038,bz=.008,cheek=.5,teeth=1),
 'laugh':dict(arc=.030,arcw=.056,sm=.020,mw=.068,op=.052,bz=.018,cheek=1.),
 'focus':dict(top=.030,bot=-.056,bz=-.020,ba=-.30,bi=.010,mw=.030,sm=-.004,ir=.038),
 'wince':dict(arc=.010,sl=.020,arcw=.050,bz=-.012,ba=-.35,mw=.052,sm=-.020,op=.030,teeth=2,cheek=.6),
 'grit':dict(top=.034,bot=-.050,bz=-.024,ba=-.42,bi=.010,ir=.034,mw=.050,sm=-.012,op=.030,teeth=2,cheek=.45),
 'roar':dict(top=.040,bz=-.014,ba=-.34,ir=.032,mw=.058,sm=.010,op=.074,cheek=.8),
 'shock':dict(rx=.055,rz=.078,ir=.024,bz=.036,ba=.15,mw=.030,sm=0,op=.064,round=1,teeth=0),
 'smirk':dict(top=.034,bz=.004,ba=-.10,mw=.046,sm=.012,sk=.022,cheek=.25),
 'sad':dict(top=.040,iz=-.012,bz=.004,ba=.42,mw=.046,sm=-.024,op=.012),
 'dizzy':dict(ir=.002,dizzy=1.,bz=.012,ba=.3,mw=.050,sm=-.004,op=.022,wob=.010),
 'lookL':dict(ix=.0,_dx=.017),'lookR':dict(_dx=-.017),'lookU':dict(iz=.018),'lookD':dict(iz=-.022)}
def jawmove(q,e,c):
    """head-space offset of skin for an expression (jaw drop and cheek lift)"""
    o=np.zeros_like(q);op=e['op']
    front=sstep(.06,-.10,q[:,1]);mz=c['mz']
    o[:,2]-=op*.42*sstep(mz+.004,mz-.055,q[:,2])*front
    r=np.sqrt(((np.abs(q[:,0])-.108)/.05)**2+((q[:,2]-(mz+.030))/.042)**2);k=np.exp(-r*r)*front*e['cheek']
    o[:,1]-=.012*k;o[:,2]+=.010*k
    return o
def outline(e,s,t,c):
    """eye opening for side s; returns x,z relative to the eye centre"""
    rx,rz=e['rx'],e['rz'];x=np.cos(t)*rx;z=np.sin(t)*rz
    x=np.sign(x)*rx*np.abs(np.cos(t))**.88;sn=np.sin(t);z=np.where(sn>0,rz*e['ut']*np.abs(sn)**.80,-rz*np.abs(sn)**1.06)
    if e['arc'] is not None:
        w=e['arcw'];x=np.cos(t)*w;u=x/w
        a=e['arc'];return x,(a*(1-u*u)*1.25-a*.35)+e['sl']*u*s
    return x,np.clip(z,e['bot'],e['top'])
def build(P,c):
    """returns mesh dict and morph dict. c: character face settings"""
    J=A(*P.J['head']);parts=[];N=24
    ez,ex=c['ez'],c['ex'];mz=c['mz']
    def surf(x,z,lift,e):
        x=np.asarray(x,F);z=np.asarray(z,F);y=P.front(x,z);q=np.c_[x,y,z].astype(float)
        g=grad(P.skull,q+J,.004);q=q+g*np.asarray(lift)[:,None];q=q+jawmove(q,e,c)
        return q
    def E(name):
        e=dict(D);e.update(c.get('base',{}));o=dict(EX[name]);o.update(c.get('ex_'+name,{}));dx=o.pop('_dx',0);e.update(o);e['op']*=c.get('opk',1.);e['_dx']=dx;return e
    names=list(EX);es={n:E(n) for n in names}
    def add(fn,faces,col,tint=(.80,.76,.92,0)):
        """fn(e)-> Nx4 (x,z,lift)"""
        pos={}
        for n in names:
            r=fn(es[n]);pos[n]=surf(r[:,0],r[:,1],r[:,2],es[n])
        col=np.asarray(col,float);n0=len(pos['neutral']);parts.append((pos,faces,np.broadcast_to(col,(n0,3)).copy(),np.tile(tint,(n0,1))))
    def disc(n=N,rings=2):
        f=[];
        for r in range(rings-1):
            for i in range(n):
                a=1+r*n+i;b=1+r*n+(i+1)%n;f+=[[a,a+n,b+n],[a,b+n,b]]
        f+=[[0,1+i,1+(i+1)%n] for i in range(n)]
        return np.array(f)
    def fill(x,z,rings,lift):
        cx=(x.max()+x.min())/2;cz=(z.max()+z.min())/2;o=[[cx,cz,lift]]
        for r in range(1,rings+1):
            k=r/rings;o+=list(np.c_[cx+(x-cx)*k,cz+(z-cz)*k,np.full(len(x),lift)])
        return np.array(o)
    t=np.linspace(0,2*np.pi,N,endpoint=False)
    EF={1:None}
    st=c.get('style','anime');GL=(1,1,1,0)
    for s in c.get('sides',(1,-1)):
        fl=(lambda f:f) 
        def eye(e): 
            x,z=outline(e,s,t,c);return x,z
        def clampin(x,z,e,m=.0015):
            """keep iris inside the eye opening"""
            if e['arc'] is not None:
                X,Z=eye(e);return x*0,Z*0+np.median(Z)
            rx,rz=e['rx']-m,e['rz']-m;r=np.sqrt((x/rx)**2+(z/rz)**2);k=np.where(r>1,1/np.maximum(r,1e-6),1);x,z=x*k,z*k
            return x,np.clip(z,e['bot']+m,min(e['top'],e['rz']*e['ut']+.0015)-m)
        def W(x,z,l,e,rings=2):
            if e['arc'] is None: return fill(s*ex+x,ez+z,rings,l)
            # shut: the white and iris fold flat onto the lash line, so half-closed blends stay clean
            w=e['arcw'];l=l if l==.0032 else .0026;ar=lambda q:(e['arc']*(1-(q/w)**2)*1.25-e['arc']*.35)+e['sl']*q/w*s
            o=[[s*ex,ez+ar(0.),l]]
            for r in range(1,rings+1):
                k=r/rings;o+=list(np.c_[s*ex+x*k,ez+ar(x*k)+(z-ar(x))*k,np.full(len(x),l)])
            return np.array(o)
        th=c.get('lash',.0085)
        def rim(e):
            x,z=eye(e);up=sstep(-.15,.85,np.sin(t));w=.0028+th*up
            if e['arc'] is not None: w=.0050
            fl=c.get('flick',0)*np.exp(-((t-(.55 if s>0 else np.pi-.55))/.16)**2)*(0 if e['arc'] is not None else 1)
            return W(x+np.cos(t)*(w*.75)+s*fl*.9,z+np.sin(t)*w+fl*.45,.0032,e)
        if st=='led':
            add(lambda e:W(*eye(e),.0040,e) if e['arc'] is None else W(eye(e)[0]+np.cos(t)*.004,eye(e)[1]+np.sin(t)*.0085,.0040,e),disc(),hexc(c['glow']),GL)
            if c.get('shine',1): add(lambda e:W(*clampin(np.cos(t)*e['rx']*.26-e['rx']*.34+e['_dx']*.5,np.sin(t)*e['rz']*.2+e['rz']*.42,e),.0060,e),disc(),[1,1,1],GL)
        elif st=='dot':
            add(lambda e:W(eye(e)[0]+np.cos(t)*.0015,eye(e)[1]+np.sin(t)*(.0015 if e['arc'] is None else .0055),.0036,e),disc(),hexc('#1b1220'),(1,1,1,0))
            add(lambda e:W(*clampin(np.cos(t)*e['rx']*.70+e['_dx']*.4,np.sin(t)*e['rz']*.46-e['rz']*.40,e,.006),.0050,e),disc(),hexc(c['iris'][1]),(1,1,1,0))
            add(lambda e:W(*clampin(np.cos(t)*e['rx']*.34-e['rx']*.30+e['_dx']*.6,np.sin(t)*e['rz']*.30+e['rz']*.40,e),.0064,e),disc(),[1,1,1],(1,1,1,0));add(lambda e:W(*clampin(np.cos(t)*e['rx']*.17+e['rx']*.34+e['_dx']*.6,np.sin(t)*e['rz']*.15-e['rz']*.36,e),.0064,e),disc(),[1,1,1],(1,1,1,0))
        if st=='anime': add(rim,disc(),INKC,(.9,.9,.9,0));add(lambda e:W(*eye(e),.0040,e),disc(),hexc(c.get('white','#fffdf8')),(.90,.88,1,0))
        def shade(e):
            x,z=eye(e)
            if e['arc'] is None: hi=min(e['rz']*e['ut'],e['top']);z=np.maximum(z,hi-.019-.10*0-(x/e['rx'])**2*.012*0)
            z=np.minimum(z,eye(e)[1]+9) ;x0,z0=eye(e)
            if e['arc'] is None: k=np.minimum(1,np.sqrt(np.maximum(0,1-np.minimum(1,np.abs(z)/(e['rz']*e['ut']))**2.5))*e['rx']/np.maximum(np.abs(x),1e-5));x=x*np.minimum(k,1)
            return W(x,z,.0047,e)
        if st=='anime': add(shade,disc(),hexc(c.get('whiteshade','#cfcbe6')),(.92,.90,1,0))
        def circ(r,ox=0,oz=0,l=.005,ry=1.22,keep=False):
            def f(e):
                R=e['ir']*r;x=e['ix']*-s+e['_dx']+ox*e['ir']+np.cos(t)*R;z=e['iz']+oz*e['ir']+np.sin(t)*R*ry
                return W(*clampin(x,z,e),l,e)
            return f
        if st=='anime':
            ic=[hexc(h) for h in c['iris']]
            add(circ(1.,l=.0053),disc(),ic[0],(.8,.8,.9,0));add(circ(.86,l=.0059),disc(),ic[1],(.8,.8,.9,0))
            add(circ(.78,0,.50,.0062,.62),disc(),ic[0],(.8,.8,.9,0))                     # lid shadow over the top of the iris
            add(circ(.60,0,-.42,.0065,.88),disc(),ic[2],(.85,.85,.92,0))
            add(circ(.46,0,.04,.0071),disc(),hexc('#1b1220'),(1,1,1,0))
            add(circ(.31,-.34,.46,.0080,1.25),disc(),[1,1,1],(1,1,1,0));add(circ(.15,.36,-.44,.0080,1.1),disc(),[1,1,1],(1,1,1,0))
        # dizzy spiral
        k=40;u=np.linspace(0,1,k);sf=np.array([[2*i,2*i+2,2*i+3] for i in range(k-1)]+[[2*i,2*i+3,2*i+1] for i in range(k-1)])
        def spiral(e):
            a=u*2*np.pi*2.4*s;r=(.004+u*.040);z=e['dizzy'];w=.0040*z
            o=[]
            for q in(-1,1): o.append(np.c_[s*ex+np.cos(a)*(r+q*w)*z,ez+np.sin(a)*(r+q*w)*1.2*z,np.full(k,.0050 if z else -.004)])
            return np.stack(o,1).reshape(-1,3)
        add(spiral,np.r_[sf,sf[:,::-1]],INKC if st!='led' else hexc(c['glow']),(1,1,1,0))
        # brow: tapered, thick
        k=9;u=np.linspace(-1,1,k);bf=np.array([[2*i,2*i+2,2*i+3] for i in range(k-1)]+[[2*i,2*i+3,2*i+1] for i in range(k-1)])
        bw=c.get('browt',.010);bl=c.get('browl',.050)
        def brow(e):
            x=s*(ex-e['bi'])+u*bl;out=u*s                                   # +1 at outer end
            z=ez+c.get('browz',.100)+e['bz']-.014*out**2-out*e['ba']*.045*1.0
            w=bw*(1-.75*np.clip(out,0,1)**1.5)*np.where(np.abs(u)>.99,.55,1)
            o=np.stack([np.c_[x,z-w,np.full(k,.007)],np.c_[x,z+w,np.full(k,.007)]],1).reshape(-1,3);return o
        if c['brow']: add(brow,np.r_[bf,bf[:,::-1]],hexc(c['brow']),(.7,.65,.8,0) if st!='led' else GL)
        # crease: a fine fold above the lid
        kc=11;uc=np.linspace(-1,1,kc);cf=np.array([[2*i,2*i+2,2*i+3] for i in range(kc-1)]+[[2*i,2*i+3,2*i+1] for i in range(kc-1)])
        def crease(e):
            up=min(e['top'],e['rz']*e['ut']) if e['arc'] is None else e['rz']*.42
            x=s*ex+uc*.036+s*.004;z=ez+up+th+.0085-.016*np.abs(uc)**2.2;w=.0015*(1-np.abs(uc)**3)+.0002
            return np.stack([np.c_[x,z-w,np.full(kc,.0026)],np.c_[x,z+w,np.full(kc,.0026)]],1).reshape(-1,3)
        if st=='anime' and c.get('crease',1): add(crease,np.r_[cf,cf[:,::-1]],hexc(c['skin'])*.60,(.85,.8,.85,0))
        # blush: soft edge by vertex colour
        def blush(e):
            x=np.cos(t)*.034;z=np.sin(t)*.019;return fill(s*c.get('bx',.118)+x,mz+.052+z+.008*e['cheek'],2,.0030)
        sk=hexc(c['skin']);bl_=sk*.45+hexc((c.get('blush') or '#f0765c'))*.55;cl=np.r_[[bl_],np.tile(bl_,(N,1)),np.tile(bl_*.9+sk*.1,(N,1))]
        if c.get('blush'): add(blush,disc(),cl,c['skintint'])
    # mouth
    M=28;h=M//2;u=np.r_[np.linspace(-1,1,h),np.linspace(1,-1,h)];up=np.r_[np.ones(h),np.zeros(h)]
    def lips(e,grow=0.,wmul=1.):
        w=e['mw'];x=u*w;cv=e['sm']*(u*u*1.0)-e['sm']*.35+e['sk']*u*.8*(u>0)*u+e['wob']*np.sin(u*8)
        if e['round']: x=u*w;rr=np.sqrt(np.maximum(0,1-u*u));z=np.where(up>0,rr*e['op']*.5,-rr*e['op']*.5)-.012
        else:
            tp=np.sqrt(np.maximum(0,1-u**4));z=cv+np.where(up>0,tp*e['op']*.10,-e['op']*np.maximum(0,1-u*u)**.62)
        return x,z
    def mrim(e):
        x,z=lips(e);g=.0044 if e['op']<.001 else .0050;nz=np.where(up>0,1,-1)*np.sqrt(np.maximum(.10,1-u*u*.9));return fill(x+u*g*.9,mz+z+nz*g*.8,2,.0022+.001)
    # mouth uses a fill that follows the curve instead of a fan, so a thin smile stays thin
    def strip(x,z,lift):
        a=np.c_[x[:h],z[:h]];b=np.c_[x[h:],z[h:]][::-1];m=(a+b)/2
        return np.r_[np.c_[a,np.full(h,lift)],np.c_[m,np.full(h,lift)],np.c_[b,np.full(h,lift)]]
    qf=[]
    for r in range(2):
        for i in range(h-1): a=r*h+i;qf+=[[a,a+h,a+h+1],[a,a+h+1,a+1]]
    qf=np.array(qf)
    def rimS(e):
        x,z=lips(e);g=.0040+(.0014 if e['op']>.001 else 0);nz=np.where(up>0,1,-1)*np.sqrt(np.maximum(.06,1-u*u*.94));return strip(x+u*g,mz+z+nz*g,.0030)
    if c.get('mouth',1): add(rimS,qf,INKC if st!='led' else hexc(c['glow']),(1,1,1,0))
    def inside(e): x,z=lips(e);return strip(x,mz+z,.0040 if e['op']>.001 else .0010)
    if c.get('mouth',1): add(inside,qf,hexc(c.get('throat','#6d1f2c')),(.8,.75,.85,0) if st!='led' else GL)
    def tongue(e):
        x,z=lips(e);lo=z[h:][::-1];hi=z[:h];d=hi-lo;top=lo+d*.42*np.sqrt(np.maximum(0,1-(x[:h]/max(e['mw'],1e-4)/.72)**2));X=np.clip(x[:h],-.72*e['mw'],.72*e['mw']);lo2=np.interp(X,x[:h],lo)
        top=np.maximum(top,lo2);l=.0050 if e['op']>.02 else .0008;return strip(np.r_[X,X[::-1]],np.r_[mz+top,(mz+lo2)[::-1]],l)
    if c.get('mouth',1) and st!='led': add(tongue,qf,hexc(c.get('tongue','#f27f86')),(.8,.72,.85,0))
    def teeth(e):
        x,z=lips(e);lo=z[h:][::-1];hi=z[:h];d=hi-lo;k=e['teeth'];b=np.maximum(lo,hi-(min(.016,e['op']*.36) if k==1 else (9 if k==2 else 0)));X=x[:h]*.97
        l=.0058 if (e['op']>.01 and k) else .0006
        return strip(np.r_[X,X[::-1]],np.r_[mz+hi,(mz+b)[::-1]],l)
    if c.get('mouth',1) and st!='led' and c.get('teeth',1): add(teeth,qf,hexc('#fffef9'),(.80,.78,.92,0))
    # join
    V={n:[] for n in names};Fs=[];C=[];T=[];o=0
    for pos,f,col,tint in parts:
        for n in names:V[n].append(pos[n])
        a=pos['neutral'];
        Fs.append(f+o);C.append(col);T.append(tint);o+=len(a)
    V={n:np.concatenate(v) for n,v in V.items()};f=np.concatenate(Fs);v0=V['neutral']
    # make every triangle face forward in at least its open pose
    big=max(names,key=lambda n:0);
    ref={n:np.cross(V[n][f[:,1]]-V[n][f[:,0]],V[n][f[:,2]]-V[n][f[:,0]]) for n in names};stack=np.stack([ref[n] for n in names]);k=np.abs(stack[:,:,1]).argmax(0);sg=stack[k,np.arange(len(f)),1]
    f=np.where((sg>0)[:,None],f[:,::-1],f)
    from person import facen
    n=facen(P,v0+J,grad(P.skull,v0+J,.006))[0]
    m=dict(v=v0+J,f=f,n=n,col=np.concatenate(C),tint=np.concatenate(T)*[1,1,1,0]+[0,0,0,.0157],ink=np.zeros(len(v0)))
    mor={k:V[k]-v0 for k in names if k!='neutral'}
    return m,mor,es
