"""Signed-distance sculpting kit: smooth blends, sparse meshing, decimation, SDF normals."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
import fast_simplification as fs
F=np.float32
def A(*x): return np.array(x,F)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def sstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ell(p,c,r,R=None):
    q=p-A(*c)
    if R is not None: q=q@np.asarray(R,F)   # columns of R are local axes
    r=A(*r); k0=np.sqrt(((q/r)**2).sum(1)); k1=np.sqrt(((q/(r*r))**2).sum(1))+1e-9
    return k0*(k0-1)/k1
def cone(p,a,b,ra,rb):
    """rounded, tapered limb"""
    a=A(*a);b=A(*b);ba=b-a;t=np.clip(((p-a)@ba)/(ba@ba),0,1)
    return np.sqrt(((p-a-t[:,None]*ba)**2).sum(1))-(ra+(rb-ra)*t)
def path(p,pts,rad,k=0.0):
    d=None
    for i in range(len(pts)-1):
        e=cone(p,pts[i],pts[i+1],rad[i],rad[i+1]); d=e if d is None else (smin(d,e,k) if k else np.minimum(d,e))
    return d
def box(p,c,h,r,R=None):
    q=p-A(*c)
    if R is not None: q=q@np.asarray(R,F)
    q=np.abs(q)-(A(*h)-r); return np.sqrt((np.maximum(q,0)**2).sum(1))+np.minimum(q.max(1),0)-r
def rot(ax,deg):
    a=np.radians(deg);c,s=np.cos(a),np.sin(a)
    return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax],F)
def plane(p,c,n):
    n=A(*n);n=n/np.linalg.norm(n); return (p-A(*c))@n
def spl(x,xs,ys):
    from scipy.interpolate import PchipInterpolator
    xs=np.asarray(xs,float);return PchipInterpolator(xs,ys)(np.clip(x,xs[0],xs[-1])).astype(F)
def mesh(fn,lo,hi,h,B=12,chunk=400000):
    """marching cubes evaluated only in blocks near the surface"""
    lo=np.array(lo,F);n=np.ceil((np.array(hi)-lo)/h/B).astype(int)
    N=n*B+1
    c=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3)
    cen=lo+(c+.5)*B*h
    dc=np.concatenate([fn(cen[i:i+chunk].astype(F)) for i in range(0,len(cen),chunk)])
    near=np.abs(dc)<B*h*.5*1.732*1.6
    G=np.empty(N,F)
    sg=np.where(dc<0,-1,1).reshape(n)
    G[:-1,:-1,:-1]=np.repeat(np.repeat(np.repeat(sg,B,0),B,1),B,2)*h*3
    G[-1]=h*3;G[:,-1]=h*3;G[:,:,-1]=h*3
    o=np.stack(np.meshgrid(*[np.arange(B+1)]*3,indexing='ij'),-1).reshape(-1,3)
    cc=c[near]
    for i in range(0,len(cc),chunk//len(o)+1):
        id=(cc[i:i+chunk//len(o)+1][:,None]*B+o[None]).reshape(-1,3)
        G[id[:,0],id[:,1],id[:,2]]=fn((lo+id*h).astype(F))
    v,f,_,_=marching_cubes(G,0.0,gradient_direction='ascent')
    return lo+v*h,f[:,::-1]
def grad(fn,v,e=.0015):
    v=v.astype(F);g=np.stack([fn(v+A(*(e*np.eye(3)[i])))-fn(v-A(*(e*np.eye(3)[i]))) for i in range(3)],1)
    return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
def simplify(v,f,n,agg=5):
    if len(f)<=n: return v,f
    v2,f2=fs.simplify(v.astype(F),f.astype(np.int32),target_count=int(n),agg=agg); return v2.astype(float),f2
def vnorm(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=np.zeros_like(v)
    for i in range(3): np.add.at(o,f[:,i],n)
    return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
def part(fn,lo,hi,h,tris,smooth_n=True,agg=5):
    v,f=mesh(fn,lo,hi,h); 
    if len(v)==0: raise ValueError('empty part')
    v,f=simplify(v,f,tris,agg)
    n=grad(fn,v,h*.6) if smooth_n else vnorm(v,f)
    return dict(v=v,f=f,n=n)
def mirror(P):
    s=np.array([-1,1,1]);return dict(P,v=P['v']*s,f=P['f'][:,::-1],n=P['n']*s)
class SurfSDF:
    """signed distance to a closed mesh, by nearest dense surface sample"""
    def __init__(s,v,f,n=350000,seed=1):
        r=np.random.default_rng(seed);a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)
        t=r.choice(len(f),n,p=a/a.sum());u=r.random((n,2));m=u.sum(1)>1;u[m]=1-u[m];w=np.c_[1-u.sum(1),u]
        N=vnorm(v,f);s.p=(v[f[t]]*w[:,:,None]).sum(1);s.n=(N[f[t]]*w[:,:,None]).sum(1);s.n/=np.linalg.norm(s.n,axis=1,keepdims=True)+1e-9
        s.t=cKDTree(s.p)
    def __call__(s,p):
        d,i=s.t.query(p,k=4,workers=2);e=p[:,None]-s.p[i]
        sd=(e*s.n[i]).sum(2);w=1/(d+1e-4);sd_=(sd*w).sum(1)/w.sum(1)
        d0=d[:,0];return np.where(d0<.004,sd_,np.sign(sd_)*d0).astype(F)
