"""Club models. Local frame: butt of the grip at the origin, shaft down -Z, face looks along +X, toe towards -Y."""
import sys;sys.path.insert(0,'tools')
from parts import *
from glb import GLB
RG=.0165
def lie(p,L,deg):
    """to head space: origin at the hosel base, sole flat on z"""
    R=rot('x',-deg);return (p-A(0,0,-L))@R.T
def club(kind,L,lieang):
    o=[];C='#dfe6ef'
    grip=lambda p:(lambda r,z:np.maximum(np.maximum(r-(RG+.0022+.0045*np.clip((z+.02)/.30+.0,-1,0)*1.0+.0007*np.sin(z*520)),z),-.30-z))(np.sqrt(p[:,0]**2+p[:,1]**2),p[:,2])
    o.append(fin(part(grip,[-.03,-.03,-.31],[.03,.03,.01],.0035,520),'#24232b',(.7,.7,.85,.2)))
    n=8;z=np.array([-.295,-.31,-L+.03,-L]);r=np.array([.0085,.0082,.0072,.0072]);t=np.linspace(0,2*np.pi,n,endpoint=False)
    v=np.concatenate([np.c_[np.cos(t)*q,np.sin(t)*q,np.full(n,h)] for q,h in zip(r,z)]);f=[]
    for i in range(3):
        for k in range(n):a,b=i*n+k,i*n+(k+1)%n;f+=[[a,a+n,b+n],[a,b+n,b]]
    nn=v.copy();nn[:,2]=0;nn/=np.linalg.norm(nn,axis=1,keepdims=True);o.append(fin(dict(v=v,f=np.array(f),n=nn),'#cfd6e2',(.62,.66,.84,1.),.8))
    H=lambda p:lie(p,L,lieang)
    b=([-.12,-.17,-L-.09],[.12,.10,-L+.09])
    if kind=='driver':
        body=lambda p:(lambda q:smax(smax(ell(q,(-.034,-.052,.026),(.064,.072,.040)),q[:,0]-.014-.10*(q[:,1]+.052)**2*-1,.008),-q[:,2]-.004,.010))(H(p))
        hos=lambda p:(lambda q:cone(p,(0,0,-L+.045),(0,0,-L-.012),.0115,.013))(p)
        o.append(fin(part(lambda p:smin(body(p),hos(p),.012),*b,.0045,900),'#e0392f',(.62,.52,.66,.9)))
        o.append(fin(part(lambda p:(lambda q:np.maximum(np.abs(body(p)-.001)-.0026,np.maximum(.004-q[:,0],np.abs(q[:,1]+.052)-.044)))(H(p)),*b,.0036,220),C,METAL,.6))
    else:
        loft={'iron':30,'wedge':46,'putter':3}[kind]
        def blade(p):
            q=H(p);Rl=rot('y',loft);l=(q-A(.0,0,0))@Rl   # loft leans the face back
            y=-q[:,1];top=.022+.040*np.clip((y+.012)/.10,0,1.2);d=np.maximum(np.abs(l[:,0]+.004)-.0085,l[:,2]-top);d=smax(d,np.maximum(y-.098,-.014-y),.016);d=smax(d,-q[:,2]-.003,.006)
            cav=ell(np.c_[l[:,0]+.020,l[:,1]+.050,l[:,2]-.030],(0,0,0),(.012,.036,.017));return smax(d,-cav,.004)
        def put(p): q=H(p);return smax(box(q,(-.022,-.040,.015),(.030,.058,.016),.008),-box(q,(-.040,-.040,.030),(.020,.026,.018),.006),.004)
        base=put if kind=='putter' else blade;hos=lambda p:cone(p,(0,0,-L+.050),(0,0,-L-.006),.0112,.0125)
        o.append(fin(part(lambda p:smin(base(p),hos(p),.010),*b,.0038,900),C if kind!='putter' else '#2b3f7d',METAL))
        if kind!='putter':
            for k in range(4):
                g=lambda p,k=k:(lambda l,q:np.maximum(np.maximum(np.abs(l[:,0]-.0050)-.0022,np.abs(l[:,2]-.012-.0085*k)-.0012),np.maximum(-q[:,1]-.082,q[:,1]+.022)))(H(p)@rot('y',loft),H(p));
                try:o.append(fin(part(g,*b,.0024,40),'#8e97a8',METAL,0))
                except Exception:pass
    return join(o)
SPEC=dict(driver=(.74,48),iron=(.665,38),wedge=(.645,36),putter=(.62,31))
if __name__=='__main__':
    import os;os.makedirs('public/models',exist_ok=True)
    for k,(L,a) in SPEC.items():
        m=club(k,L,a);g=GLB();g.material('plain');i=g.mesh('Club_'+k,m,0,False);g.roots=[g.node(name='club_'+k,mesh=i)];g.save(f'public/models/club_{k}.glb',dict(length=L,lie=a));print(k,len(m['f']))
