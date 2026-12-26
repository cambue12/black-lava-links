"""Body + head sculpt for one character. Everything returns signed distance so parts blend into one skin."""
from base import *
from sculpt import *
FLIP=np.array([-1,1,1],F)
class Person:
    def __init__(s,c):
        s.c=c;s.v,s.J=warp(c);v=s.v
        keep=(v[:,2]>.0)
        W=base_weights(list(PARENT));ix=list(PARENT).index
        bad=W[:,ix('head')]+sum(W[:,ix(k+'.'+S)] for S in 'LR' for k in('foot','toe'))
        T=TRI[(bad[TRI]<.5).all(1)]
        used=np.unique(T);re=-np.ones(NB,int);re[used]=np.arange(len(used))
        # soften anatomy away from the hands
        vv=v.copy();h=sum(W[:,ix(b)] for b in PARENT if any(b.startswith(f) for f in FNG+['hand']))
        import scipy.sparse as sp
        e=np.r_[TRI[:,[0,1]],TRI[:,[1,2]],TRI[:,[2,0]]];M=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(NB,NB)).tocsr();M=((M+M.T)>0).astype(float);D=sp.diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M
        for i in range(14): vv+= (D@vv-vv)*(.55*(1-h)+.10*h*(i<5))[:,None]
        s.mh=SurfSDF(vv[used],re[T],420000);s.mv=vv;s.mw=W
        s.head_c=np.array(s.J['head'])+[0,0,0]
    # --- head -----------------------------------------------------------
    def skull(s,p):
        """head without nose and ears (used to seat hair, hats and face)"""
        c=s.c;q=p-A(*s.J['head']);w=c.get('hw',1.);hh=c.get('hh',1.);jw=c.get('jaw',1.)
        q=q/A(w,1,hh)
        d=ell(q,(0,.012,.275),(.218,.222,.215))
        d=smin(d,ell(q,(0,-.028,.150),(.176*jw,.180,.150)),.10)
        d=smin(d,ell(q,(0,-.105,.045),(.075*jw,.085,.052)),.075)
        x=np.abs(q[:,0]);m=np.c_[x,q[:,1:]]
        d=smin(d,ell(m,(.112*jw,-.105,.115),(.066,.068,.060)),.07)          # cheeks
        d=smax(d,-ell(q,(0,-.42,.235),(.30,.20,.12)),.10)                    # flatter eye plane
        return d*min(w,hh,1)
    def nose(s,p):
        c=s.c;q=p-A(*s.J['head']);n=c.get('nose',1.);z=c.get('nosez',.142)
        y=s.front(0,z)-.004
        d=ell(q,(0,y-.004,z),(.029*n,.029*n,.023*n))
        return smin(d,ell(q,(0,y+.012,z+.030),(.016*n,.022,.036)),.03)
    def front(s,x,z):
        """y of the face surface at (x,z), head space (cached height field)"""
        if not hasattr(s,'hf'):
            from scipy.interpolate import RectBivariateSpline as R
            X=np.arange(-.26,.261,.005);Z=np.arange(-.03,.49,.005);g=np.stack(np.meshgrid(X,Z,indexing='ij'),-1).reshape(-1,2).astype(F);y=np.full(len(g),-.42,F);J=A(*s.J['head'])
            for _ in range(70): y=np.minimum(y+s.skull(np.c_[g[:,0],y,g[:,1]]+J)*.95,.1)
            s.hf=R(X,Z,y.reshape(len(X),len(Z)))
        r=s.hf(np.atleast_1d(np.asarray(x,float)),np.broadcast_to(np.asarray(z,float),np.atleast_1d(x).shape),grid=False)
        return r.astype(F) if len(r)>1 else float(r[0])
    def ear(s,p):
        q=p-A(*s.J['head']);q=np.c_[np.abs(q[:,0]),q[:,1:]];w=s.c.get('hw',1.)
        R=rot('y',-14)@rot('z',-24)
        c=(.212*w,.035,.165);L=(q-A(*c))@R
        d=ell(L,(0.006,0,0),(.020,.040,.056))
        d=smin(d,ell(L,(.004,.004,-.045),(.015,.022,.022)),.02)
        d=smax(d,-ell(L,(.024,-.004,.006),(.014,.022,.034)),.010)            # bowl
        d=smin(d,ell(L,(.012,-.030,-.006),(.012,.010,.014)),.012)            # tragus
        return d
    # --- body -----------------------------------------------------------
    def limbs(s,p):
        f=s.c.get('limb',1.);q=np.c_[np.abs(p[:,0]),p[:,1:]];j=lambda k:s.J[k+'.L']
        ua,fo,ha=j('upperarm'),j('forearm'),j('hand');mid=fo*.62+ha*.38
        a=path(q,[ua+[-.01,0,-.012],fo,mid,ha],np.array([.050,.0435,.046,.036])*f,.018)
        th,sh,ft=j('thigh'),j('shin'),j('foot');cf=sh*.62+ft*.38+[.004,.012,0]
        l=path(q,[th+[0,.004,-.02],sh,cf,ft],np.array([.078,.061,.064,.050])*f,.03)
        return a,l
    def body(s,p):
        a,l=s.limbs(p);J=s.J;q=np.c_[np.abs(p[:,0]),p[:,1:]]
        ha=J['hand.L'];fo=J['forearm.L'];u=(ha-fo)/np.linalg.norm(ha-fo);t=(q-A(*ha))@A(*u)
        near=np.minimum(a,np.maximum(t*0+np.linalg.norm(q-A(*(ha+u*.10)),axis=1)-.16,0))<.05
        z0=J['hips'][2]-.06;z1=J['neck'][2]+.0
        tz=(p[:,2]>z0-.05)&(p[:,2]<z1+.03)&(q[:,0]<.24)
        m=np.full(len(p),.3,F);k=near|tz
        if k.any(): m[k]=s.mh(p[k])
        hand=sstep(-.05,.0,t)*(np.linalg.norm(q-A(*(ha+u*.10)),axis=1)<.19)
        lim=np.minimum(a,l);arm=np.where(near&(t<0)&(t>-.2),a*.8+np.clip(m,-.05,.05)*.2,a)
        d=arm*(1-hand)+m*hand;d=np.where(hand>=.999,m,d)
        tor=smax(smax(m,z0-p[:,2],.01),p[:,2]-z1,.02);tor=np.where(tz,tor,.3)
        d=smin(d,tor,.03);d=smin(d,l,.02)
        nr=s.c.get('neck',.056);n=cone(p,J['neck']-[0,-.004,.05],J['head']+[0,.014,.10],nr*1.15,nr)
        d=smin(d,n,.03)
        ft=J['foot.L'];d=smin(d,path(q,[ft,ft+[0,-.03,-.045],J['toe.L']],[.050,.040,.030],.02),.02)
        return s.under(p,d)
    wear=()
    def under(s,p,d):
        """skin is carved to sit just inside whatever is worn, so nothing pokes through"""
        for fn,cut,gap in s.wear:
            k=sstep(.012,.045,-cut(p));m=k>0
            if m.any(): d[m]=np.maximum(d[m],np.minimum(fn(p[m])+gap,.05)*k[m]+(1-k[m])*d[m])
        return d
    def covered(s,p):
        o=np.zeros(len(p),bool)
        for fn,cut,gap in s.wear:o|=(cut(p)<-.03)&(fn(p)<-.002)
        return o
    def skin(s,p):
        h=s.skull(p);h=smin(h,s.nose(p),.016);h=smin(h,s.ear(p),.010)
        z=p[:,2]-s.J['head'][2]
        out=h.copy();m=h<.6;m=z<.16
        if m.any(): out[m]=smin(h[m],s.body(p[m]),.022)
        return out
def facen(P,v,n):
    """clean cartoon shading: the head is lit as one smooth form, so the shadow edge is a single curve. Ears and a hint of nose keep their own shape."""
    H=A(*P.J['head']);w=P.c.get('hw',1.);hh=P.c.get('hh',1.);q=(v-H)/np.array([w,1,hh]);r=np.array([.205,.235,.250]);s=(q-np.array([0,.02,.225]))/(r*r);s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-9
    s[:,2]+=.10;s/=np.linalg.norm(s,axis=1,keepdims=True)
    k=sstep(-.005,.055,q[:,2]);ear=sstep(.180,.205,np.abs(q[:,0]))*sstep(-.03,.0,q[:,1])*sstep(.30,.26,q[:,2]);k=k*(1-ear)
    z=P.c.get('nosez',.142);nd=np.linalg.norm((q-np.array([0,P.front(0,z)-.03,z]))/np.array([1.,1.,1.25]),axis=1);k=k*(1-.42*np.exp(-(nd/.030)**2))
    o=n*(1-k)[:,None]+s*k[:,None];return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-9),k
CHARS={
 'nalu':dict(),
 'kimo':dict(leg=.86,shoulder=.200,arm=.98,cov=(.20,0),limb=1.14,hw=1.10,hh=.98,jaw=1.14,hipw=.105,tw=.09,hand=1.5,neck=.070,nose=1.28,torso=1.02),
 'theo':dict(cov=(.33,0),leg=1.14,torso=1.10,shoulder=.165,arm=1.14,limb=.93,hw=.98,hh=1.0,jaw=.98,hand=1.5,nose=1.12),
 'mika':dict(cov=(.06,0),leg=1.08,torso=1.04,shoulder=.150,arm=1.06,limb=.90,hw=.97,jaw=.95,hand=1.36,nose=.92,neck=.050),
}
