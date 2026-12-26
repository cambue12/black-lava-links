"""Hair, hats, clothes and shoes. All sized from the character's own skeleton and head."""
from person import *
from face import hexc,INKC
CLOTH=(.64,.62,.84,0);WHITE=(.70,.68,.88,0);HAIRT=(.60,.56,.68,.26);METAL=(.66,.70,.86,1.);LEATHER=(.66,.60,.68,.45)
def fin(m,col,tint,ink=1.):
    n=len(m['v']);m['col']=np.tile(hexc(col) if isinstance(col,str) else col,(n,1)).astype(float);m['tint']=np.tile(tint,(n,1)).astype(float);m['ink']=np.full(n,ink,float) if np.isscalar(ink) else ink;return m
def join(ms):
    o=0;F_=[]
    for m in ms:F_.append(m['f']+o);o+=len(m['v'])
    r=dict(f=np.concatenate(F_))
    keys=[k for k in ms[0] if k!='f']
    for k in keys:r[k]=np.concatenate([m[k] for m in ms])
    return r
def sheet(g,th,close=False,flip=False):
    """solid, thin surface from a grid of points (rows x cols x 3); close joins the last column to the first"""
    R,Cc=g.shape[:2];P0=g.reshape(-1,3);ix=lambda r,c:r*Cc+c%Cc
    q=[(ix(r,c),ix(r,c+1),ix(r+1,c+1),ix(r+1,c)) for r in range(R-1) for c in range(Cc if close else Cc-1)]
    q=np.array(q);f=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
    if flip:f=f[:,::-1]
    n=vnorm(P0,f);N=len(P0);v=np.r_[P0+n*th/2,P0-n*th/2];ff=[f,f[:,::-1]+N]
    ed=[(ix(0,c),ix(0,c+1)) for c in range(Cc if close else Cc-1)][::-1]+[(ix(R-1,c+1),ix(R-1,c)) for c in range(Cc if close else Cc-1)]
    if not close: ed+=[(ix(r+1,0),ix(r,0)) for r in range(R-1)]+[(ix(r,Cc-1),ix(r+1,Cc-1)) for r in range(R-1)]
    if flip:ed=[(b,a) for a,b in ed]
    for a,b in ed: ff.append(np.array([[a,a+N,b+N],[a,b+N,b]]))
    f=np.concatenate(ff);return dict(v=v,f=f,n=np.r_[n,-n]*.0+vnorm(v,f))
def frames(P):
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    r=np.array([0,0,1.]) if abs(T[0,2])<.9 else np.array([0,1.,0]);U=[]
    u=np.cross(T[0],r);u/=np.linalg.norm(u)
    for t in T: u=u-t*(u@t);u/=np.linalg.norm(u)+1e-9;U.append(u)
    U=np.array(U);return T,U,np.cross(T,U)
def lock(P,rad,sides=5,flat=1.,twist=0.,groove=.0):
    """one sculpted clump swept along a curve; closed, tapered tip"""
    n=len(P);T,U,V=frames(P);a=np.linspace(0,2*np.pi,sides,endpoint=False);v=[];nn=[]
    for i in range(n):
        q=a+twist*i;c,s=np.cos(q),np.sin(q);rr=rad[i]*(1+groove*np.cos(q*2+i))
        d=(U[i]*c[:,None]+V[i]*s[:,None]*flat);v.append(P[i]+d*np.reshape(rr,(-1,1)));nn.append(d)
    v=np.concatenate(v+[[P[0]-T[0]*rad[0]*.4],[P[-1]+T[-1]*rad[-1]*1.1]]);nn=np.concatenate(nn+[[-T[0]],[T[-1]]])
    f=[]
    for i in range(n-1):
        for k in range(sides):
            p,q=i*sides+k,i*sides+(k+1)%sides;f+=[[p,q,q+sides],[p,q+sides,p+sides]]
    for k in range(sides): f+=[[n*sides,(k+1)%sides,k],[n*sides+1,(n-1)*sides+k,(n-1)*sides+(k+1)%sides]]
    f=np.array(f);nn/=np.linalg.norm(nn,axis=1,keepdims=True);return dict(v=v,f=f,n=nn)
def curl(root,d0,L,r0,seg,wave,turns,droop,phase,side):
    """curly lock path"""
    d=np.array(d0,float);d/=np.linalg.norm(d);u=np.linspace(0,1,seg);p=np.array(root,float);P=[p.copy()];st=L/(seg-1)
    for i in range(1,seg): d=d+np.array([side[0],side[1],-droop])*(1/(seg-1));d/=np.linalg.norm(d);p=p+d*st;P.append(p.copy())
    P=np.array(P);T,U,V=frames(P);a=phase+u*turns*2*np.pi;w=wave*np.sin(np.minimum(u*2.2,1)*np.pi/2)
    P=P+(U*np.cos(a)[:,None]+V*np.sin(a)[:,None])*w[:,None]
    return P,r0*(.72+.55*np.sin(np.pi*np.minimum(u*1.25,1)))*(1-.62*u**2.2)
# ------------------------------------------------------------------ hair
def hs(P,p): return P.skull(p)
def cap(P,th,region,tris,bump=None,h=.007):
    """hair volume hugging the scalp; region(q)->signed distance of the hairline (negative = hair)"""
    J=A(*P.J['head'])
    def f(p):
        q=p-J;d=hs(P,p)-th
        if bump is not None:d=d-bump(q)
        return smax(d,region(q),.022)
    w=.36;return part(f,J+[-w,-.36,-.02],J+[w,.36,.60],h,tris)
def hairline(front,side,back,q,wv=0.):
    """height of the hairline around the head: front/side/back heights blended by angle"""
    a=np.arctan2(np.abs(q[:,0]),-q[:,1]);h=np.where(a<np.pi/2,front+(side-front)*sstep(.55,1.45,a),side+(back-side)*sstep(1.6,2.6,a))
    return (h+wv*np.sin(a*9))-q[:,2]
def nalu_hair(P):
    J=P.J['head'];rng=np.random.default_rng(11);col='#4b2a22';out=[]
    c=cap(P,.020,lambda q:hairline(.305,.10,.03,q,.006)*.8,520);out.append((fin(c,col,HAIRT),'scalp'))
    def add(root_dir,d,L,r,wave,turns,droop,side,seg=8,sides=5,tag=None,lift=.0):
        rd=np.array(root_dir,float);rd/=np.linalg.norm(rd);o=np.array([0,.012,.235])
        t=.30
        for _ in range(40): t-=float(P.skull((J+o+rd*t)[None].astype(F))[0])*.9
        root=J+o+rd*(t-.004+lift)
        pth,ra=curl(root,d,L,r,seg,wave,turns,droop,rng.uniform(0,6.28),side);m=lock(pth,ra,sides,.88,.35,.10)
        o_=m['v']-(J+[0,.02,.22]);o_/=np.linalg.norm(o_,axis=1,keepdims=True);m['n']=m['n']*.72+o_*.45;m['n']/=np.linalg.norm(m['n'],axis=1,keepdims=True)
        n=len(pth);u=np.r_[np.repeat(np.linspace(0,1,n),sides),0,1];x=root[0]
        tag=tag or ('hairL' if x>.05 else 'hairR' if x<-.05 else 'hairB');m=fin(m,col,HAIRT);m['u']=u;out.append((m,tag))
    # big side and back masses: rings of ropes from crown to nape
    for el,n,L,r in ((62,7,.27,.030),(38,12,.31,.031),(14,13,.31,.031),(-10,12,.27,.029),(-30,8,.21,.026)):
        for i in range(n):
            az=-128+256*(i+.5*(int(el)%4==2))/(n-1+.5) if n>1 else 0;az+=rng.uniform(-5,5)
            a=np.radians(az);e=np.radians(el+rng.uniform(-5,5));rd=np.array([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)])
            if rd[1]<-.34 and el<50: continue
            sd=np.sign(rd[0]) if abs(rd[0])>.12 else 0
            d=rd*[1.5,.9,.7]+[sd*.35,.10,.30 if el<50 else -.25]
            add(rd,d,L*rng.uniform(.98,1.22),r*rng.uniform(.95,1.18),.023,rng.uniform(1.2,1.8),1.55+.5*(el>30),(sd*.25,.12))
    # fringe curls tumbling over the forehead
    for i,x in enumerate(np.linspace(-1,1,8)):
        rd=(x*.60,-.70,.74+.06*(1-x*x));add(rd,(x*.75+.12*(-1)**i,-1.0,.25),.118+.050*abs(x),.025,.012,1.25,3.4,(x*.9,.25),seg=7,tag='scalp')
    for x in np.linspace(-.8,.8,4): add((x*.6,-.38,.95),(x*.9,-.7,.7),.17,.028,.014,1.2,2.3,(x*1.2,-.2),seg=7,tag='scalp')
    return out
def kimo_hair(P):
    J=P.J['head']
    def bump(q):
        a=np.arctan2(q[:,0],-q[:,1]);top=sstep(.34,.43,q[:,2]);fr=sstep(.05,-.13,q[:,1])
        return .021*sstep(.33,.40,q[:,2])*sstep(.03,-.10,q[:,1])*(1+.75*np.abs(np.sin(q[:,0]*30)))+.0035*np.sin(a*15)*sstep(.25,.36,q[:,2])*(1-top)
    def reg(q):
        d=hairline(.325,.215,.045,q)*.8
        sb=ell(np.c_[np.abs(q[:,0]),q[:,1:]],(.225,-.045,.165),(.040,.038,.085))       # sideburns
        return smin(d,sb,.03)
    c=cap(P,.012,reg,900);out=[(fin(c,'#868c99',(.62,.62,.82,0)),'scalp')];rng=np.random.default_rng(4);o=np.array([0,.012,.235])
    for el,cnt in((86,4),(68,11),(51,17),(34,21),(17,21),(1,18),(-14,14)):                                    # short tight curls, crown to nape
        for i in range(cnt):
            a=np.radians(360*(i+.5*(int(el)%4==0)+(.5 if el<40 else 0))/cnt+rng.uniform(-7,7));e=np.radians(el+rng.uniform(-4,4));rd=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);t=.30
            for _ in range(40): t-=float(P.skull((J+o+rd*t)[None].astype(F))[0])*.9
            root=o+rd*t
            if reg(root[None].astype(F))[0]>.006: continue
            sg=np.array([-rd[1],rd[0],0]);sg/=np.linalg.norm(sg)+1e-6;d=rd*.75+sg*(1 if i%2 else -1)*.9+[0,0,.35 if el>30 else -.25];top=el>40
            pth,ra=curl(J+root+rd*.004,d,.078 if top else .064,.0330 if top else .0290,5,.011,.9,1.1,rng.uniform(0,6.28),(sg[0]*.4,sg[1]*.4));m=lock(pth,ra,5,.9,.3,.0)
            k=m['v']-(J+o);k/=np.linalg.norm(k,axis=1,keepdims=True);m['n']=m['n']*.62+k*.62;m['n']/=np.linalg.norm(m['n'],axis=1,keepdims=True);m=fin(m,'#a3a9b4' if (i+int(el))%3 else '#b4bac4',(.62,.62,.82,.16));m['u']=np.zeros(len(m['v']));out.append((m,'scalp'))
    y=P.front(0,.115)
    def mst(p):
        q=p-A(*J);x=np.abs(q[:,0]);yy=P.front(q[:,0],np.full(len(q),.10));s=q[:,1]-yy
        m=np.c_[x,s,q[:,2]]
        d=smin(ell(m,(.024,-.008,.115),(.034,.026,.021),rot('y',14)),ell(m,(.062,-.005,.102),(.040,.023,.0175),rot('y',30)),.018)
        d=smin(d,ell(m,(.098,-.002,.080),(.017,.015,.017)),.02)
        return d+.0016*np.sin(x*170+q[:,2]*60)
    m=part(mst,J+[-.13,-.32,.05],J+[.13,-.12,.15],.004,620);out.append((fin(m,'#8b919e',(.62,.62,.82,.3)),'stache'));return out
def tuft_set(P,specs,col,tint=HAIRT,sides=5,seg=6,tag='scalp'):
    J=P.J['head'];o=[]
    for root,d,L,r,droop,side in specs:
        pth,ra=curl(J+np.array(root),d,L,r,seg,.004,.6,droop,1.,side);m=fin(lock(pth,ra,sides,.62,.1,.0),col,tint);m['u']=np.r_[np.repeat(np.linspace(0,1,seg),sides),0,1];o.append((m,tag))
    return o
def theo_hair(P):
    c=cap(P,.018,lambda q:hairline(.330,.13,.035,q,.010)*.8,1200,lambda q:-.007*np.abs(np.sin(np.arctan2(q[:,0],-q[:,1])*8+q[:,2]*5))**3);col='#2f1c18';out=[(fin(c,col,HAIRT),'scalp')];w=P.c['hw']
    sp=[]
    for s in(1,-1):
        sp+=[((s*.205*w,-.045,.225),(s*.75,-.25,-.35),.135,.034,1.3,(s*.5,0)),((s*.215*w,-.005,.235),(s*1.,.05,-.25),.150,.036,1.0,(s*.6,0)),((s*.20*w,.09,.215),(s*.85,.4,-.4),.135,.036,1.1,(s*.4,.2)),((s*.150*w,.16,.18),(s*.5,.8,-.5),.125,.036,1.,(s*.3,.2)),((s*.055,.20,.16),(s*.2,1.,-.6),.115,.036,1.2,(s*.3,.2))]
        sp+=[((s*.150*w,-.150,.315),(s*.6,-.6,-.6),.085,.022,1.6,(s*.4,.1)),((s*.080*w,-.185,.335),(s*.45,-.7,-.6),.070,.019,1.6,(s*.5,.2))]
    return out+tuft_set(P,sp,col)
def mika_hair(P):
    J=P.J['head'];col='#2b2735';T=(.55,.55,.74,.20)
    def bump(q): a=np.arctan2(q[:,0],-q[:,1]);return -.0068*np.abs(np.sin(a*9.5+q[:,2]*2.5))**3*sstep(-.02,.10,q[:,1]+.12)
    c=cap(P,.022,lambda q:hairline(.330,.150,.030,q)*.8,2300,bump);out=[(fin(c,col,T),'scalp')]
    w=P.c['hw'];sp=[]
    for s in(1,-1): sp+=[((s*.196*w,-.105,.315),(s*.28,-.10,-1.),.225,.034,.5,(-s*.32,-.05)),((s*.212*w,-.055,.30),(s*.18,.0,-1.),.165,.032,.4,(-s*.2,.05))]
    for x,L,sw in((-.118,.112,-.10),(-.070,.098,.10),(-.020,.092,.22),(.032,.100,.30),(.082,.112,.34),(.128,.100,.16)): sp.append(((x*w,-.205+.55*x*x*4,.338),(x*.9+sw,-.42,-.72),L,.030,1.5,(sw*.8,.10)))   # swept fringe under the visor
    out+=tuft_set(P,sp,col,T,6,8)
    # ponytail: root knot, then one full swept mass with carved strand lines
    base=J+np.array([0,.185,.405]);pts=np.array([[0,0,0],[0,.075,.050],[0,.165,.050],[0,.255,.005],[0,.325,-.065],[0,.370,-.140]])+base
    from scipy.interpolate import CubicSpline
    pth=CubicSpline(np.linspace(0,1,6),pts)(np.linspace(0,1,13));r=np.array([.030,.040,.050,.057,.061,.062,.060,.056,.050,.042,.033,.022,.010])
    m=lock(pth,r,14,.80,.0,0);k=np.arange(14);gr=np.where(k%2==0,1.05,.90)
    v=m['v'][:13*14].reshape(13,14,3);v=pth[:,None]+(v-pth[:,None])*gr[None,:,None];m['v'][:13*14]=v.reshape(-1,3)
    # ragged tip: longer outer strands
    m=fin(m,col,T);m['u']=np.r_[np.repeat(np.linspace(0,1,13),14),0,1];out.append((m,'tail'))
    for s,dz in((1,.03),(-1,-.02)):
        e=pth[9:].copy();e=np.r_[e,[e[-1]+[s*.02,.035,-.055+dz*.4]]];e[:,0]+=s*np.linspace(.012,.028,5);mm=fin(lock(e,np.array([.026,.024,.020,.013,.005]),6,.7),col,T);mm['u']=np.r_[np.repeat(np.linspace(.75,1,5),6),.75,1];out.append((mm,'tail'))
    def tie(p): q=p-A(*(base+[0,.018,.018]));R=rot('x',-32);l=q@R.T;return np.sqrt((np.sqrt(l[:,0]**2+l[:,2]**2)-.036)**2+l[:,1]**2)-.012
    out.append((fin(part(tie,base-.07,base+.09,.005,260),'#ff8fb8',CLOTH),'scalp'));return out
# ------------------------------------------------------------------ head wear
def shades(P):
    J=P.J['head'];out=[];z0=.375;R=rot('x',28)
    def loc(p):
        q=p-A(*J);return np.c_[q[:,0],(q[:,1:]-A(-.254,.396))@R[1:,1:]]
    def lens(g):
        def f(p):
            l=loc(p);x=np.abs(l[:,0])-.062;e=(np.abs(x/.052)**3.2+np.abs((l[:,2]+.0)/.032)**3.2)**(1/3.2);d2=(e-1)*.030;yb=l[:,1]+.055*(np.abs(l[:,0])/.12)**2*-1.
            return smax(d2-g,np.abs(yb)-(.010 if g>0 else .012),.005)
        return f
    fr=lambda p:np.maximum(np.minimum(np.minimum(smax(lens(.009)(p),-lens(-.001)(p),.003),(lambda l:box(l,(0,.0,.012),(.020,.007,.006),.004))(loc(p))),1),-1)
    b=(J+[-.17,-.34,.32],J+[.17,-.05,.50])
    out.append((fin(part(fr,*b,.0042,520),'#20222c',(.7,.7,.85,.9),.8),'scalp'))
    out.append((fin(part(lambda p:lens(-.0012)(p),*b,.0045,160),'#2c4a78',(.60,.62,.80,1.),.0),'scalp'))
    for s in(1,-1):
        w=P.c['hw'];pts=[J+[s*.118,-.222,.396]]
        for y,z,lift in((-.165,.392,.050),(-.13,.386,.054),(-.06,.360,.046),(.0,.325,.034),(.05,.285,.0245)):
            q=np.array([[s*.45,y,z]])+J
            for _ in range(60):q[0,0]-=s*(float(P.skull(q.astype(F))[0])-lift)*.8
            pts.append(q[0])
        g=np.stack([np.array(pts)+[0,0,.007],np.array(pts)-[0,0,.007]]);out.append((fin(sheet(g,.008,flip=s<0),'#20222c',(.7,.7,.85,.5),.8),'scalp'))
    return out
def bucket(P):
    J=A(*P.J['head']);w=P.c['hw'];R=rot('x',-9);o=J+A(0,.012,.330)
    prof=[(-.02,.252),(.0,.250),(.07,.238),(.145,.222),(.180,.204),(.196,.170)]
    zs,rs=zip(*prof)
    def L(p): return (p-o)@R
    def rad(l,k=2.25): return (np.abs(l[:,0]/w)**k+np.abs(l[:,1])**k)**(1/k)
    def crown(p):
        l=L(p);r=rad(l);return smax(r-spl(l[:,2],zs,rs),np.maximum(l[:,2]-.200,-.012-l[:,2]),.030)
    def brim(p):
        l=L(p);r=rad(l,2.1);a=np.arctan2(l[:,0],-l[:,1]);out=.372+.006*np.sin(3*a+.6)
        z=.004-.060*np.clip((r-.235)/.135,0,1.3)**1.15-.012*np.sin(2*a+.5)*np.clip((r-.24)/.13,0,1)
        d=np.maximum(np.abs(l[:,2]-z)*.86-.0065,np.maximum(r-out,.222-r));return d
    def shell(p): return smax(smin(crown(p),brim(p),.010),-(P.skull(p)-.012),.004)
    bd=(o-A(.42,.42,.16),o+A(.42,.44,.22));out=[(fin(part(shell,*bd,.0065,1700),'#f1cf69',(.72,.62,.62,0)),'scalp')]
    def band(p): l=L(p);return np.maximum(np.abs(crown(p)-.002)-.005,np.abs(l[:,2]-.024)-.016)
    out.append((fin(part(band,*bd,.005,360),'#2a9d6a',(.60,.62,.80,0),.7),'scalp'))
    return out
def visor(P):
    J=A(*P.J['head']);R=rot('x',6);o=J+A(0,.0,.345)
    def L(p): return (p-o)@R
    def band(p): l=L(p);return smax(np.abs(P.skull(p)-.030)-.009,np.abs(l[:,2])-.024,.006)
    def brim(p):
        l=L(p);x=l[:,0];y=l[:,1];z=-.010-.040*(x/.24)**2-.10*np.clip(-y-.20,0,1);e=np.sqrt((x/.232)**2+((y+.10)/.300)**2)
        d=np.maximum(np.abs(l[:,2]-z)*.9-.0062,(e-1)*.23);return np.maximum(np.maximum(d,-(P.skull(p)-.022)),y+.075)
    def pipe(p): l=L(p);return np.sqrt((P.skull(p)-.041)**2+(l[:,2]-.0165)**2)-.0052
    bd=(o-A(.32,.44,.14),o+A(.32,.32,.10))
    return [(fin(part(lambda p:np.minimum(band(p),brim(p)),*bd,.0055,1200),'#fffdf8',WHITE),'scalp'),(fin(part(pipe,*bd,.0042,420),'#ff6fa3',CLOTH,.0),'scalp')]
# ------------------------------------------------------------------ clothes
def soften(m,fn,e=.017):
    """light cloth by its broad shape, so folds read as soft shapes and not as broken facets; hems and linings keep their own normals"""
    g=grad(fn,m['v'],e);d=(g*m['n']).sum(1);k=sstep(.25,.7,d)[:,None];n=m['n']*(1-k)+g*k;m['n']=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9);return m
class Top:
    """torso + sleeves, hollowed at every opening"""
    def __init__(s,P,prof,sl,sr,hem,neck=.074,th=.009,fold=.004,hemw=None,sexp=2.3):
        s.P=P;J=P.J;s.zs=[a[0] for a in prof];s.rx=[a[1] for a in prof];s.ry=[a[2] for a in prof];s.cy=[a[3] for a in prof]
        s.ua=J['upperarm.L'];s.el=J['forearm.L'];s.ax=(s.el-s.ua);s.al=np.linalg.norm(s.ax);s.ax/=s.al;s.sl=sl;s.sr=sr;s.hem=hem;s.neck=neck;s.th=th;s.fold=fold;s.hemw=hemw;s.e=sexp
    def torso(s,p):
        z=p[:,2];rx=spl(z,s.zs,s.rx);ry=spl(z,s.zs,s.ry);cy=spl(z,s.zs,s.cy)
        r=(np.abs(p[:,0]/rx)**s.e+np.abs((p[:,1]-cy)/ry)**s.e)**(1/s.e);return (r-1)*np.minimum(rx,ry)*.92
    def tq(s,p):
        q=np.c_[np.abs(p[:,0]),p[:,1:]];l=q-A(*s.ua);t=l@A(*s.ax);return q,t,np.sqrt(np.maximum((l*l).sum(1)-t*t,0))
    def sleeve(s,p):
        if s.sl is None:return np.full(len(p),1.,F)
        q,t,r=s.tq(p);return r-spl(t,[-.06,0,s.sl*.5,s.sl+.02],s.sr)
    def solid(s,p,g=0):
        z1=s.zs[-1];d=smax(s.torso(p),p[:,2]-z1,.035)
        if s.sl: q,t,r=s.tq(p);d=smin(d,smax(s.sleeve(p),-t-.05,.02),.035)
        q,t,r=s.tq(p)
        f=s.fold*(.7*np.sin(t*62+p[:,1]*26)*np.exp(-((t-.09)/.05)**2)+.8*np.sin(p[:,2]*50+np.abs(p[:,0])*34+p[:,1]*10)*np.exp(-((p[:,2]-s.zs[1])/.045)**2))
        return d-f-g
    def hz(s,p): return s.hem+(s.hemw(p) if s.hemw else 0)
    def cut(s,p,e=0):
        d=(s.hz(p)+e)-p[:,2]
        if s.sl: q,t,r=s.tq(p);d=np.maximum(d,np.minimum(t-(s.sl-e),.135-r))
        return d
    def f(s,p):
        d=smax(s.solid(p),s.cut(p),.006)
        inn=np.maximum(s.solid(p)+s.th,-s.cut(p,.045))                                          # recess behind each hem
        inn=np.maximum(inn,0*inn-9)
        d=np.maximum(d,-inn)
        J=s.P.J['neck'];nk=np.sqrt(p[:,0]**2+(p[:,1]-J[1]+.012)**2);d=np.maximum(d,-np.maximum(nk-s.neck,(J[2]-.035)-p[:,2]))
        if not s.sl:                                                                             # armholes
            q=np.c_[np.abs(p[:,0]),p[:,1:]];d=smax(d,-(np.linalg.norm((q-A(*(s.ua+[.030,0,-.022])))*A(1,1.0,.80),axis=1)-.068),.008)
        return d
    def mesh(s,tris,h=.0062): return soften(s._mesh(tris,h),s.solid)
    def _mesh(s,tris,h=.0062):
        b=s.zs;w=max(max(s.rx)+.02,(s.ua+s.ax*(s.sl or 0))[0]+.10 if s.sl else 0);return part(s.f,[-w,-.24,b[0]-.05],[w,.24,b[-1]+.04],h,tris)
    def uv(s,m):
        """per-corner uv: torso unrolled in the upper 70% of the sheet, sleeves below"""
        v=m['v'];f=m['f'];c=v[f];q,t,r=s.tq(v.astype(F));st=s.solid(v.astype(F));z0,z1=s.zs[0],s.zs[-1]
        cy=np.interp(v[:,2],s.zs,s.cy);a=np.arctan2(v[:,0],-(v[:,1]-cy))/(2*np.pi)+.5
        uT=np.c_[a,.02+.66*np.clip((z1-v[:,2])/(z1-z0),0,1)]
        l=np.c_[np.abs(v[:,0]),v[:,1:]]-s.ua;B=np.cross(s.ax,[0,1,0]);B/=np.linalg.norm(B);aa=np.arctan2(l@[0,1.,0],l@B)/(2*np.pi)+.5
        uS=np.c_[aa*.5+np.where(v[:,0]<0,.5,0),.72+.26*np.clip((t+.05)/((s.sl or .1)+.07),0,1)]
        fc=c.mean(1).astype(F);is_s=(s.sleeve(fc)<s.torso(fc)+.012)&(s.tq(fc)[1]>-.045) if s.sl else np.zeros(len(f),bool)
        U=np.where(is_s[:,None,None],uS[f],uT[f]);w=np.where(is_s,.5,1.)
        d=U[:,:,0].max(1)-U[:,:,0].min(1);wrap=d>w*.5
        for i in np.where(wrap)[0]:
            lo=U[i,:,0]-( .5 if is_s[i] and c[i,:,0].mean()<0 else 0)<w[i]*.5;U[i,lo,0]+=w[i]
        U[is_s,:,0]=np.where(U[is_s,:,0]>1,U[is_s,:,0]-0,U[is_s,:,0])
        # weld corners that share vertex and uv
        key=np.c_[f.reshape(-1),np.round(U.reshape(-1,2)*4096).astype(int)];uq,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
        vi=uq[:,0];r={k:m[k][vi] for k in m if k!='f'};r['f']=inv.reshape(-1,3);r['uv']=U.reshape(-1,2)[ix];return r
def on(fn,p,dirv,lift=0.):
    """slide points along dirv until they sit on the surface"""
    p=np.array(p,float);d=np.array(dirv,float);d=np.broadcast_to(d,p.shape)
    for _ in range(50): p=p+d*np.clip(fn(p.astype(F)),-.02,.05)[:,None]*.8
    return p-d*lift
def collar(P,T,col,tint,wid=.040,gap=.018,tip=.030,rise=.022,spread=.0):
    """shirt collar: a standing band that folds over into two pointed leaves"""
    J=P.J['neck'];c=np.array([0,J[1]-.006,0]);out=[]
    n=15;a=np.linspace(-1,1,n);phi=a*(np.pi-gap/.075)                      # 0 = back
    r0=T.neck-.004;ztop=J[2]+rise-.012*(np.abs(a)**3)
    d=np.stack([np.sin(phi),np.cos(phi),0*a],1);ft=np.abs(a)**6
    A0=c+d*r0+np.c_[0*a,0*a,ztop-.026];A1=c+d*(r0+.003)+np.c_[0*a,0*a,ztop]
    w=wid+tip*ft;A2=c+d*(r0+.016)[None].T if False else c+d*(r0+.017)+np.c_[0*a,0*a,ztop-.004]
    A3=c+d*(r0+w*.62)[:,None]+np.c_[np.sign(a)*ft*spread,-ft*.010,ztop-w*.55];A4=c+d*(r0+w)[:,None]+np.c_[np.sign(a)*ft*spread*1.6,-ft*.012,ztop-w*1.05]
    for X,l in((A3,.010),(A4,.007)):
        s=T.solid(X.astype(F));g=grad(T.solid,X.astype(F),.004);X+=np.where(s<l,l-s,-(s-l)*.8)[:,None]*g
    g=np.stack([A0,A1,A2,A3,A4]);return fin(sheet(g,.0075),col,tint)
def buttons(T,pts,r,col):
    o=[]
    for x,z in pts:
        p=on(T.solid,[[x,-.3,z]],[0,1,0]);g=grad(T.solid,p.astype(F),.004)[0];b=p[0];R=np.array([np.cross(g,[0,0,1]),np.cross(np.cross(g,[0,0,1]),g),g]);R/=np.linalg.norm(R,axis=1,keepdims=True)
        t=np.linspace(0,2*np.pi,8,endpoint=False);ring=lambda q,h:b+q*(np.cos(t)[:,None]*R[0]+np.sin(t)[:,None]*R[1])+g*h
        v=np.r_[ring(r,.0),ring(r*.85,.0045),[b+g*.0035]];f=[]
        for i in range(8): j=(i+1)%8;f+=[[i,j,j+8],[i,j+8,i+8],[i+8,j+8,16]]
        f=np.array(f);
        if (np.cross(v[f[2,1]]-v[f[2,0]],v[f[2,2]]-v[f[2,0]])@g)<0:f=f[:,::-1]
        o.append(fin(dict(v=v,f=f,n=vnorm(v,f)),col,WHITE,.55))
    return o
def patch(fn,cx,cz,w,h,side,lift=.006,th=.006,shape=None,nx=5,nz=5):
    """pocket panel that follows the cloth underneath; side: 'front' or (+1/-1) for hip sides"""
    u,v=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,nz));
    if shape is not None:u,v=shape(u,v)
    if side=='front': p=np.stack([cx+u*w,np.full_like(u,-.32),cz-v*h],-1).reshape(-1,3);q=on(fn,p,[0,1,0],lift);fl=False
    else: p=np.stack([np.full_like(u,.45*side),cx+u*w*side,cz-v*h],-1).reshape(-1,3);q=on(fn,p,[-side,0,0],lift);fl=False
    return sheet(q.reshape(nz,nx,3),th,flip=True)
class Legs:
    """shorts or trousers"""
    def __init__(s,P,waist,end,hip,leg,fold=.004,cy=.004,seat=.016,th=.009,under=None):
        s.under=under
        s.P=P;s.waist=waist;s.end=end;s.hip=hip;s.leg=leg;s.fold=fold;s.cy=cy;s.seat=seat;s.th=th;J=P.J;s.th_=J['thigh.L'];s.sh=J['shin.L'];s.ft=J['foot.L']
    def ctr(s,z): J=s;x=np.interp(z,[s.ft[2],s.sh[2],s.th_[2]],[s.ft[0],s.sh[0],s.th_[0]]);y=np.interp(z,[s.ft[2],s.sh[2],s.th_[2]],[s.ft[1],s.sh[1],s.th_[1]]);return x.astype(F),y.astype(F)
    def solid(s,p):
        q=np.c_[np.abs(p[:,0]),p[:,1:]];z=p[:,2];hz=[a[0] for a in s.hip];rx=spl(z,hz,[a[1] for a in s.hip]);ry=spl(z,hz,[a[2] for a in s.hip])
        r=np.sqrt((p[:,0]/rx)**2+((p[:,1]-s.cy)/ry)**2);h=smax((r-1)*np.minimum(rx,ry),(hz[0]-z),.03)
        h=smin(h,ell(q,(.055,s.cy+ry.mean()*.62,s.th_[2]+.005),(.070,.060+s.seat,.075)),.04)
        x,y=s.ctr(z);lz=[a[0] for a in s.leg];lr=spl(z,lz,[a[1] for a in s.leg]);l=np.sqrt((q[:,0]-x)**2+((q[:,1]-y)*.96)**2)-lr;l=smax(l,z-(s.th_[2]+.03),.03)
        d=smin(h,l,.022);d=smax(d,-(q[:,0]-.003)-.0,.004) if False else d
        f=s.fold*(np.sin(z*75+q[:,0]*40)*np.exp(-((z-s.sh[2])/.05)**2)+np.sin(z*60-q[:,0]*70)*np.exp(-((z-s.th_[2]+.05)/.04)**2))
        d=d-f
        if s.under is not None:
            k=sstep(.0,.03,z-s.under.hz(p));d=np.maximum(d,(s.under.solid(p)+.013)*k-(1-k)*.02)
        return d
    def f(s,p):
        z=p[:,2];d=smax(s.solid(p),np.maximum(s.end-z,z-s.waist),.006);inn=np.maximum(s.solid(p)+s.th,z-(s.end+.05));return np.maximum(d,-inn)
    def mesh(s,tris,h=.0062): return soften(s._mesh(tris,h),s.solid)
    def _mesh(s,tris,h=.0062): return part(s.f,[-.30,-.24,s.end-.03],[.30,.26,s.waist+.03],h,tris)
def skirt(P,zt,zb,rt,rb,n,cols,cy=.004,rows=(0,.14,.5,.80,.878,.880,.944,.946,1.),lift=0.,band=None):
    """box-pleated skirt, each pleat folded"""
    rows=np.array(rows);a=[];off=[]
    for i in range(n): b=2*np.pi*i/n;w=2*np.pi/n;a+=[b,b+w*.70,b+w*.86];off+=[1.,1.,-1.25]
    a=np.array(a);off=np.array(off);g=[]
    for r in rows:
        z=zt+(zb-zt)*r;R=rt+(rb-rt)*r**.82;pl=.0072*min(1,r*1.6+.05);rr=R+off*pl+lift;g.append(np.stack([np.sin(a)*rr,cy-np.cos(a)*rr*.90,np.full(len(a),z)-.004*np.sin(a*3)*r],1))
    m=sheet(np.array(g),.007,close=True,flip=True);
    # split normals per pleat face for crisp folds
    v,f=m['v'],m['f'];N=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    sm=m['n'];vi=f.reshape(-1);nn=np.repeat(N,3,0)*.4+sm[vi]*.6;nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    key=np.c_[vi,np.round(nn*5)];_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();m=dict(v=v[vi[ix]],f=inv.reshape(-1,3),n=nn[ix])
    m['smooth']=sm[vi[ix]]
    m=fin(m,cols[0],WHITE);inner=vi[ix]>=len(rows)*len(a);m['ink'][:]=.03
    if lift: return m
    if band: rr=(vi[ix]%(len(rows)*len(a)))//len(a);b=(rr>=5)&(rr<=6)
    m['col'][inner]=hexc('#cfc9e4');side=np.cross(m['v']*[1,1,0],m['n'])[:,2]/(np.linalg.norm(m['v'][:,:2],axis=1)+1e-9);m['col'][(np.abs(side)>.35)&~inner]=hexc('#d6d0ec')
    if band: m['col'][b&~inner]=hexc(band)
    return m
def ring_strip(P,zf,rf,th,col,tint,n=36,h=.012,cy=.004,sy=.9,ink=.5):
    a=np.linspace(0,2*np.pi,n,endpoint=False);g=[]
    for dz in(h/2,-h/2): r=rf(a,dz);g.append(np.stack([np.sin(a)*r,cy-np.cos(a)*r*sy,zf(a)+dz],1))
    return fin(sheet(np.array(g),th,close=True,flip=True),col,tint,ink)
# ------------------------------------------------------------------ shoes
def shoe(P,st):
    """left shoe; mirrored for the right"""
    J=P.J;a=J['foot.L'];S=st.get('s',1.);R=rot('z',9);o=A(a[0],a[1],0)
    def L(p): l=(p-o)@R;return l/S
    def half(y): return spl(-y,[-.085,-.06,.0,.07,.14,.20,.235],[.030,.062,.072,.080,.094,.084,.034])
    cx=lambda y:.010*sstep(.0,.2,-y)-.004
    def foot(l,g=0): return (np.abs(l[:,0]-cx(l[:,1]))-half(l[:,1]))*.86-g
    def ends(l,g=0): return np.maximum(-.228-g-l[:,1],l[:,1]-.080-g)
    def topz(y): return spl(-y,[-.08,-.03,.03,.09,.16,.225],[.125,.130,.125,.098,.082,.046])
    def upper(l,g=0):
        x=(l[:,0]-cx(l[:,1]))/(half(l[:,1])+g);y=l[:,1];tz=topz(y)+g;prof=np.maximum(0,1-np.abs(x)**2.6)**(1/2.2)*tz
        d=smax((l[:,2]-prof)*.72,smax(foot(l,g),ends(l,g),.03),.018);return smax(d,.012-l[:,2],.004)
    def op(l): return cone(l,(0,.004,.075),(0,.004,.2),.050,.054)
    up=lambda p:smax(upper(L(p)),-op(L(p)),.006)
    sole=lambda p:(lambda l:smax(smax(smax(foot(l,.007),ends(l,.007),.035),l[:,2]-.030-.010*sstep(.10,.23,-l[:,1]),.006),.001-l[:,2],.004))(L(p))
    tg=lambda p:(lambda l:smax(ell(l,(0,-.040,.122),(.036,.016,.040),rot('x',38)),-op(l),.004))(L(p))
    lo=[o[0]-.13*S,o[1]-.27*S,-.004];hi=[o[0]+.15*S,o[1]+.12*S,.20*S];out=[]
    out.append(fin(part(up,lo,hi,.0055,620),st['upper'],st.get('ut',WHITE)));out.append(fin(part(sole,lo,hi,.0052,360),st['sole'],st.get('st',CLOTH),.8));out.append(fin(part(tg,lo,hi,.005,130),st.get('tongue',st['upper']),st.get('ut',WHITE),.7))
    def over(reg,g,t,col,tint=CLOTH,ink=.55,h=.0042):
        out.append(fin(part(lambda p:(lambda l:np.maximum(np.maximum(np.abs(upper(l)-.001)-g,reg(l)),-op(l)))(L(p)),lo,hi,h,t),col,tint,ink))
    if 'toe' in st: over(lambda l:np.maximum(l[:,1]+.150-.15*np.abs(l[:,0]),.028-l[:,2]),.0036,130,st['toe'],st.get('ut',CLOTH))
    if 'stripe' in st: over(lambda l:np.maximum(np.abs((l[:,1]+.052)+(l[:,2]-.06)*.75)-.012,np.maximum(.030-l[:,2],l[:,2]-.105)),.0046,120,st['stripe'])
    if 'heel' in st: over(lambda l:np.maximum(.030-l[:,1],np.maximum(.030-l[:,2],l[:,2]-.108)),.0046,130,st['heel'])
    if st.get('lace'):
        for k in range(3):
            y=-.072-.028*k;z=float(topz(np.array([y]))[0]);g=lambda p,y=y,z=z:(lambda l:box(l,(0,y,z+.001),(.030,.0058,.0052),.004))(L(p));out.append(fin(part(g,lo,hi,.0042,28),st['lace'],WHITE,.6))
    if 'welt' in st: over(lambda l:np.abs(l[:,1]+.120+.35*np.abs(l[:,0]))-.005,.0044,90,st['welt'])
    ft=a
    if 'sock' in st:
        zt=st['sockz'];sk=lambda p:(lambda q:np.maximum(np.maximum(np.sqrt((q[:,0]-ft[0]+.0)**2+(q[:,1]-ft[1])**2)-spl(q[:,2],[.06,.12,zt],[.058*st.get('sr',1),.060*st.get('sr',1),.067*st.get('sr',1)])-.0012*np.sin(q[:,2]*240),q[:,2]-zt),.08-q[:,2]))(p)
        out.append(fin(part(sk,[ft[0]-.09,ft[1]-.09,.07],[ft[0]+.09,ft[1]+.09,zt+.02],.0055,110),st['sock'],WHITE,.8))
    return join(out)
def glove(P,side,body):
    """glove cut from the hand itself: same topology and weights, so it can never part from the fingers"""
    J=P.J;ha=J['hand.'+side];fo=J['forearm.'+side];u=(ha-fo)/np.linalg.norm(ha-fo);v,f=body['v'],body['f'];t=(v-ha)@u
    k=(np.linalg.norm(v-(ha+u*.10),axis=1)<.20)&(t>-.020)&(v[:,0]*(1 if side=='L' else -1)>.2);ff=f[k[f].all(1)];used=np.unique(ff);re=-np.ones(len(v),int);re[used]=np.arange(len(used));ff=re[ff]
    e=np.sort(np.r_[ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]],1);uq,c=np.unique(e,axis=0,return_counts=True);bd=np.unique(uq[c==1])
    tt=t[used];off=.0024+.0060*np.exp(-((tt+.004)/.012)**2);off[bd]=.0005
    base=v[used].copy();base[bd]+=u*np.clip(-.018-tt[bd],-.02,.02)[:,None]
    k2=(np.linalg.norm(v-(ha+u*.10),axis=1)<.20)&(t>.004)&(v[:,0]*(1 if side=='L' else -1)>.2);body['col'][k2]=hexc('#fffdf8');body['tint'][k2]=WHITE
    m=fin(dict(v=base+body['n'][used]*off[:,None],f=ff,n=body['n'][used].copy()),'#fffdf8',WHITE);m['w']=body['w'][used].copy()
    q=np.abs(tt-.010)<.0045;m['col'][q]=hexc('#d9d4ea');return m
