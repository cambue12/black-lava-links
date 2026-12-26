"""Builds one character end to end: python tools/build.py nalu"""
import sys,math,io,pickle,os,time
from parts import *; import face as Fc; from glb import GLB
import cairocffi as cairo
from scipy.spatial import cKDTree
EXTRA={}
for t in('hairL','hairR','hairB'):
    for i in(1,2,3): EXTRA[f'{t}{i}']='head' if i==1 else f'{t}{i-1}'
for i in(1,2,3,4): EXTRA[f'tail{i}']='head' if i==1 else f'tail{i-1}'
for t in('skirtF','skirtB','skirtL','skirtR','shirtF','shirtB'): EXTRA[t]='hips'
EXTRA['club']='root'
BONES=list(PARENT)+list(EXTRA);PAR={**PARENT,**EXTRA};IX={b:i for i,b in enumerate(BONES)}
SKT=(.78,.59,.63,0)
LOOK={
 'nalu':dict(skin='#c68448',st=(.80,.60,.62,0),ez=.205,ex=.078,mz=.078,iris=['#3a1f14','#8a5226','#c98a45'],brow='#3a1f1a',browt=.0075,browz=.094,lash=.0100,flick=.014,blush='#ee6a4a',skintint=(.80,.60,.62,0)),
 'kimo':dict(skin='#bd7443',st=(.78,.60,.62,0),ez=.205,ex=.082,mz=.066,iris=['#2c1a12','#6d4226','#a8703c'],brow='#7f8592',browt=.0125,browl=.047,browz=.094,lash=.0062,base=dict(rx=.045,rz=.060,ir=.0375,ut=.86),blush='#e2553c',skintint=(.78,.60,.62,0),ex_neutral=dict(sm=.012,mw=.034),ex_laugh=dict(mw=.062,op=.056)),
 'theo':dict(skin='#e9b287',st=(.79,.60,.62,0),ez=.205,ex=.080,mz=.078,iris=['#0f4a33','#2f9d62','#8fe0a0'],brow='#2f1c18',browt=.0165,browl=.052,browz=.095,lash=.0072,blush='#f2805f',skintint=(.79,.60,.62,0),ex_smile=dict(sm=.022,mw=.070,op=.046)),
 'mika':dict(skin='#dc9f6d',st=(.79,.60,.62,0),ez=.202,ex=.077,mz=.078,iris=['#2e1a5e','#6a45b8','#ab8be6'],brow='#25222d',browt=.0075,browz=.092,lash=.0112,flick=.019,blush='#f0705a',skintint=(.79,.60,.62,0),ex_neutral=dict(sm=.011,mw=.034),base=dict(rx=.048,rz=.064,ut=.84)),
}
# ---------------------------------------------------------------- textures
def canvas(w,h,bg):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h);c=cairo.Context(s);c.set_source_rgb(*hexc(bg));c.paint();return s,c
def png(s):
    from PIL import Image
    b=io.BytesIO();s.write_to_png(b);b.seek(0);im=Image.open(b).convert('RGB').quantize(56,Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);o=io.BytesIO();im.save(o,'PNG',optimize=True);return o.getvalue()
def tex(n,T):
    z0,z1=T.zs[0],T.zs[-1];W,H=(2048,1024) if n=='kimo' else (1024,1024);vz=lambda z:(.02+.66*(z1-z)/(z1-z0))*H;PX=W/ (2*np.pi*np.mean(T.rx)*.95);PZ=.66*H/(z1-z0)
    def band(c,z,h,col): c.set_source_rgb(*hexc(col));c.rectangle(0,vz(z),W,h*PZ);c.fill()
    def line(c,pts,w,col='#1a141c'): c.set_source_rgb(*hexc(col));c.set_line_width(w);c.move_to(*pts[0]);[c.line_to(*p) for p in pts[1:]];c.stroke()
    if n=='nalu':
        s,c=canvas(W,H,'#ff8fb8');zz=.640;band(c,zz,.0125,'#fffdf8');band(c,zz-.0125,.0125,'#ffd34a');band(c,zz-.025,.0055,'#fffdf8')
        x=.5*W;line(c,[(x-.017*PX,vz(z1)),(x-.017*PX,vz(.692)),(x+.017*PX,vz(.692)),(x+.017*PX,vz(z1))],3,'#c2548a')
        c.set_source_rgb(*hexc('#ff74a8'));c.rectangle(0,.925*H,W,.02*H);c.fill();c.set_source_rgb(*hexc('#fffdf8'));c.rectangle(0,.945*H,W,.012*H);c.fill()
    if n=='kimo':
        s,c=canvas(W,H,'#1f7fd6');rng=np.random.default_rng(5)
        def flower(x,y,r,a,col,cen,sx,sy):
            c.save();c.translate(x,y);c.scale(sx,sy);c.rotate(a)
            for k in range(3):                                                     # leaves
                c.save();c.rotate(2.1*k+.5);c.move_to(0,0);c.curve_to(r*.5,-r*.55,r*1.2,-r*.5,r*1.55,0);c.curve_to(r*1.2,r*.35,r*.5,r*.35,0,0);c.set_source_rgb(*hexc('#2b9a5a' if k%2 else '#1d6fb0'));c.fill();c.restore()
            for k in range(5):
                c.save();c.rotate(k*2*np.pi/5);c.move_to(0,0);c.curve_to(-r*.75,-r*.35,-r*.62,-r*1.15,-r*.08,-r*.98);c.curve_to(r*.0,-r*.90,r*.02,-r*.9,r*.08,-r*.98);c.curve_to(r*.62,-r*1.15,r*.75,-r*.35,0,0)
                c.set_source_rgb(*hexc(col));c.fill_preserve();c.set_source_rgba(*INKC,.55);c.set_line_width(r*.07);c.stroke();c.restore()
            c.arc(0,0,r*.24,0,7);c.set_source_rgb(*hexc(cen));c.fill();c.restore()
        cols=[('#ff6a3d','#ffe08a'),('#fffaf0','#ffc93c'),('#ffd34a','#ff6a3d'),('#fffaf0','#ff8a4d'),('#ff6a3d','#ffd34a')]
        def field(x0,x1,y0,y1,px,pz,step):
            r=.0300;ny=int((y1-y0)/(step*pz))+1;nx=max(3,round((x1-x0)/(step*px)));k=0
            for j in range(ny+1):
                for i in range(nx):
                    X=x0+(i+.5*(j%2)+rng.uniform(-.13,.13))*(x1-x0)/nx;Y=y0+(j+rng.uniform(-.13,.13))*step*pz;a=rng.uniform(0,6.28);q=cols[(i*2+j*3)%5]
                    for dx in(-(x1-x0),0,(x1-x0)):
                        if x0-60<X+dx<x1+60:c.save();c.rectangle(x0,y0-.02*H,x1-x0,y1-y0+.04*H);c.clip();flower(X+dx,Y,r*1000,a,*q,px/1000,pz/1000);c.restore()
        field(0,W,0,.70*H,PX,PZ,.078)
        for k in(0,1): field(k*W/2,(k+1)*W/2,.72*H,H,W/2/.50,.26*H/(T.sl+.02),.076)
        x=.5*W;line(c,[(x+.012*PX,vz(z1)),(x+.012*PX,vz(z0))],4,'#124a86')
    if n=='theo':
        s,c=canvas(W,H,'#fff3dc');zz=.668;band(c,zz,.0165,'#ff9a4d');band(c,zz-.0205,.0165,'#3bb0a4')
        x=.5*W;line(c,[(x-.016*PX,vz(z1)),(x-.016*PX,vz(z0))],3,'#b89a78')
        c.set_source_rgb(*hexc('#e6d3b4'));c.rectangle(0,.945*H,W,.006*H);c.fill()
    if n=='mika':
        s,c=canvas(W,H,'#7fd0f6');za,zb=z1,z1-.175
        # her right shoulder and side are white, cut on the diagonal front and back
        f=[(.5*W+.045*PX,vz(za)),(.5*W-.125*PX,vz(zb))];b0=[(-.045*PX,vz(za)),(.125*PX,vz(zb))]
        c.set_source_rgb(*hexc('#fffdf8'));c.move_to(f[0][0],0);c.line_to(*f[0]);c.line_to(*f[1]);c.line_to(*b0[1]);c.line_to(b0[0][0],vz(za));c.line_to(b0[0][0],0);c.close_path();c.fill()
        for q in(f,b0,[(p[0]+W,p[1]) for p in b0]): line(c,q,.0085*PX,'#ff6fa3')
    return png(s)
# ---------------------------------------------------------------- outfits
def outfit(n,P):
    J=P.J;o={}
    if n=='nalu':
        T=Top(P,[(.535,.106,.088,.004),(.60,.100,.084,.0),(.665,.118,.092,-.002),(.725,.140,.098,.002),(.775,.130,.088,.010),(.812,.088,.072,.014)],.120,[.072,.076,.077,.073],.540,fold=.0045)
        o['top']=(T,T.mesh(1900),[collar(P,T,'#ff8fb8',CLOTH,wid=.036,tip=.022)]+buttons(T,[(0,.755),(0,.725),(0,.697)],.0072,'#fffdf8'))
        rf=lambda r:.118+(.240-.118)*r**.82
        sk=skirt(P,.572,.312,.118,.240,20,['#fffdf6'],band='#ff8fb8')
        wb=ring_strip(P,lambda a:np.full(len(a),.566),lambda a,dz:np.full(len(a),.1205),.012,'#fffdf6',WHITE,36,.026)
        L=Legs(P,.55,.365,[(.36,.142,.122),(.47,.138,.116),(.56,.106,.090)],[(.30,.090),(.40,.090),(.50,.084)],fold=0,seat=-.022);sh=L.mesh(520)
        o['bottom']=[('skirt',sk),('skirt',wb),('legs',fin(sh,'#ffc2d8',CLOTH))]
        st=dict(upper='#fffdf8',sole='#ff9cc0',stripe='#ff5c97',heel='#ff5c97',lace='#dcd8ea',sock='#fffdf8',sockz=.150)
        o['glove']=1
    if n=='kimo':
        hw=lambda p:-.008*np.cos(np.arctan2(p[:,0],-p[:,1])*2)
        T=Top(P,[(.345,.212,.170,-.002),(.43,.208,.170,-.010),(.52,.196,.162,-.014),(.62,.184,.136,-.004),(.69,.172,.104,.008),(.745,.108,.080,.014)],.128,[.082,.092,.096,.094],.355,neck=.088,hemw=hw,fold=.0055,sexp=2.5)
        o['top']=(T,T.mesh(2100),[collar(P,T,'#2a8ce4',CLOTH,wid=.034,gap=.030,tip=.026,rise=.018,spread=.010)]+buttons(T,[(0,.64),(0,.575),(0,.51),(0,.445),(0,.39)],.0075,'#f4e3b8'))
        L=Legs(P,.43,.215,under=T,hip=[(.30,.172,.144),(.38,.172,.144),(.45,.160,.132)],leg=[(.20,.102),(.30,.099),(.42,.090)],fold=.004,cy=.004,seat=.020)
        o['bottom']=[('legs',fin(L.mesh(1300),'#dbbd88',(.64,.58,.66,0)))]+[('legs',fin(patch(L.solid,.0,.345,.042,.006,s,.004,.006),'#c9a870',CLOTH,.6)) for s in(1,-1)]
        st=dict(upper='#8b4a2b',ut=LEATHER,sole='#e8d5b0',tongue='#7a3f24',heel='#74391f',welt='#6a3219',lace='#5a2c18',sock='#f6f0e2',sockz=.132,s=1.0,sr=1.10)
    if n=='theo':
        hw=lambda p:.030*np.abs(np.sin(np.arctan2(p[:,0],-p[:,1])))**1.5-.006
        T=Top(P,[(.535,.166,.128,.0),(.62,.156,.118,.0),(.70,.146,.108,.0),(.79,.156,.106,.002),(.85,.142,.092,.010),(.898,.090,.074,.014)],.142,[.074,.083,.089,.090],.545,neck=.078,hemw=hw,fold=.005,sexp=2.6)
        pk=lambda u,v:(u,np.where(v>.6,v+.22*(1-np.abs(u)),v))
        o['top']=(T,T.mesh(2100),[collar(P,T,'#fff3dc',WHITE,wid=.044,gap=.030,tip=.034,rise=.020,spread=.010),fin(patch(T.solid,.066,.752,.032,.036,'front',.004,.006,pk),'#fff3dc',WHITE,.6),fin(patch(T.solid,.066,.782,.034,.007,'front',.007,.006),'#f7e6c6',WHITE,.6)]+buttons(T,[(0,.81),(0,.755),(0,.70),(0,.625),(0,.58)],.0072,'#b77a45'))
        L=Legs(P,.60,.338,under=T,hip=[(.42,.150,.128),(.50,.154,.130),(.62,.140,.112)],leg=[(.32,.100),(.42,.098),(.55,.092)],fold=.0045,seat=.016)
        q=[('legs',fin(L.mesh(1300),'#a89a5e',(.60,.58,.70,0)))]
        for s in(1,-1): q+=[('legs',fin(patch(L.solid,.002,.425,.036,.036,s,.007,.012),'#a89a5e',(.60,.58,.70,0),.7)),('legs',fin(patch(L.solid,.002,.457,.040,.012,s,.014,.008),'#998b50',(.60,.58,.70,0),.7))]
        o['bottom']=q;st=dict(upper='#fffdf8',sole='#2a9d6a',toe='#2a9d6a' if False else '#fffdf8',stripe='#2a9d6a',heel='#2a9d6a',lace='#dcd8ea',sock='#fffdf8',sockz=.178);st.pop('toe')
    if n=='mika':
        T=Top(P,[(.560,.106,.086,.004),(.625,.100,.082,.0),(.70,.118,.092,-.004),(.765,.134,.096,.0),(.82,.116,.082,.010),(.858,.078,.066,.014)],None,None,.565,neck=.066,fold=.003)
        o['top']=(T,T.mesh(1700),[collar(P,T,'#fffdf8',WHITE,wid=.030,gap=.022,tip=.020,rise=.020)]+buttons(T,[(0,.792),(0,.764)],.0066,'#fffdf8'))
        L=Legs(P,.592,.082,[(.42,.142,.124),(.50,.142,.122),(.60,.108,.090)],[(.07,.080),(.14,.075),(.28,.078),(.40,.092),(.53,.088)],fold=.004,seat=.014)
        def stripe(p):  return np.maximum(np.maximum(np.abs(L.solid(p)-.001)-.004,np.abs(p[:,1]-L.ctr(p[:,2])[1])-.017),np.maximum(np.maximum(.10-p[:,2],p[:,2]-.572),.05-np.abs(p[:,0])))
        def outer(p): x,_=L.ctr(p[:,2]);return np.maximum(stripe(p),x*.98-np.abs(p[:,0]))
        q=[('legs',fin(L.mesh(1700),'#2b3f7d',(.62,.62,.86,0))),('legs',fin(part(outer,[-.25,-.1,.09],[.25,.1,.60],.0052,560),'#7fd0f6',CLOTH,.3))]
        q.append(('legs',ring_strip(P,lambda a:np.full(len(a),.578),lambda a,dz:np.full(len(a),.1185),.013,'#fffdf8',WHITE,36,.024,sy=.84)))
        o['bottom']=q;st=dict(upper='#fffdf8',sole='#ff6fa3',heel='#2b3f7d',stripe='#cfd6ee',lace='#dcd8ea',sock='#fffdf8',sockz=.13,sr=.86)
    s=shoe(P,st);r=mirror(s);r.update(col=s['col'],tint=s['tint'],ink=s['ink']);o['shoes']=join([s,r]);o['L']=L;o['sockz']=st['sockz'];return o
HAIR=dict(nalu=nalu_hair,kimo=kimo_hair,theo=theo_hair,mika=mika_hair);HAT=dict(kimo=shades,theo=bucket,mika=visor)
# ---------------------------------------------------------------- skinning
def allweights(P):
    W=np.zeros((NB,len(BONES)));W[:,:P.mw.shape[1]]=P.mw;return cKDTree(P.mv),W
def smoothw(m,W,it):
    import scipy.sparse as sp
    v,f=m['v'],m['f'];_,inv=np.unique(np.round(v*2000),axis=0,return_inverse=True);inv=inv.ravel();n=inv.max()+1;g=inv[f];e=np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]
    M=((sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr()));M=((M+M.T)>0).astype(float);D=sp.diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M
    w=np.zeros((n,W.shape[1]));w[inv]=W
    for _ in range(it): w=.5*w+.5*(D@w)
    return w[inv]
def skinw(P,KW,v,mode='body'):
    kd,W0=KW;d,i=kd.query(v,k=8,workers=2);w=1/(d+.004)**2;w/=w.sum(1,keepdims=True);W=(W0[i]*w[:,:,None]).sum(1);J=P.J
    # keep left and right apart
    for S,s in(('L',1),('R',-1)):
        k=sstep(-.012,.012,v[:,0]*s)
        for b in BONES:
            if b.endswith('.'+S) and (b.startswith('thigh') or b.startswith('shin')): W[:,IX[b]]*=k
    if mode in('body',):
        k=sstep(J['head'][2]-.02,J['head'][2]+.055,v[:,2])*(np.abs(v[:,0])<.34);W=W*(1-k)[:,None];W[:,IX['head']]+=k
    if mode in('body','legs'):
        for S,s in(('L',1),('R',-1)):
            z=J['foot.'+S][2];k=(1-sstep(z-.03,z+.03,v[:,2]))*(v[:,0]*s>0);W*= (1-k)[:,None];W[:,IX['foot.'+S]]+=k
    if mode=='legs':
        for b in BONES:
            if b.startswith(('spine','chest')) : W[:,IX['hips']]+=W[:,IX[b]];W[:,IX[b]]=0
            if b.startswith(('upperarm','forearm','hand','clav','thumb','index','middle','ring','pinky')):W[:,IX[b]]=0
    if mode=='top':
        for b in BONES:
            if b.startswith(('thigh',)): W[:,IX['hips']]+=W[:,IX[b]];W[:,IX[b]]=0
            if b.startswith(('head','neck')): W[:,IX['chest']]+=W[:,IX[b]];W[:,IX[b]]=0
    return W/np.maximum(W.sum(1,keepdims=True),1e-9)
def fingerw(P,v,W):
    """every finger owns its vertices outright; neighbours never drag each other"""
    J=P.J;W=W.copy()
    for S,sg in(('L',1),('R',-1)):
        ha=J['hand.'+S];pl=(J['index1.'+S]+J['ring1.'+S])/2;near=np.where((np.linalg.norm(v-pl,axis=1)<.21)&(v[:,0]*sg>.2))[0];p=v[near];u=pl-ha;L=np.linalg.norm(u);u/=L
        best=np.full(len(p),9.);who=np.zeros(len(p),int);S_=np.zeros((5,len(p)));LL=[]
        for i,f in enumerate(FNG):
            q=[J[f'{f}{k}.{S}'] for k in(1,2,3,4)];ln=[np.linalg.norm(q[k+1]-q[k]) for k in range(3)];cum=np.r_[0,np.cumsum(ln)];LL.append(cum);dm=np.full(len(p),9.);ss=np.zeros(len(p))
            for k in range(3):
                e=(q[k+1]-q[k])/ln[k];t=(p-q[k])@e;tc=np.clip(t,0 if k else -.05,ln[k] if k<2 else 9);d=np.linalg.norm(p-q[k]-tc[:,None]*e,axis=1);b=d<dm-1e-6;dm[b]=d[b];ss[b]=(cum[k]+tc)[b]
            S_[i]=ss;dm=dm+(ss<0)*.0;b=dm<best;best[b]=dm[b];who[b]=i
        hand=np.zeros((len(p),W.shape[1]));al=(p-ha)@u;hh=sstep(-.028,.018,al);hand[:,IX['hand.'+S]]=hh;hand[:,IX['forearm.'+S]]=1-hh
        for i,f in enumerate(FNG):
            m=who==i;s=S_[i];c=LL[i];r=.009;b0=(.022,.004) if i==0 else (.010,.010);a1=sstep(-b0[0],b0[1],s);a2=sstep(c[1]-r,c[1]+r,s);a3=sstep(c[2]-r,c[2]+r,s)
            if i==0:a1=a1*(best<.030)
            w=np.zeros_like(hand);w[:,IX[f'{f}1.{S}']]=a1*(1-a2);w[:,IX[f'{f}2.{S}']]=a1*a2*(1-a3);w[:,IX[f'{f}3.{S}']]=a1*a2*a3;w+=hand*(1-a1)[:,None];hand_=w
            W[near[m]]=hand_[m]*sstep(-.045,-.02,al[m])[:,None]+W[near[m]]*(1-sstep(-.045,-.02,al[m]))[:,None]
    return W/W.sum(1,keepdims=True)
def one(v,b): W=np.zeros((len(v),len(BONES)));W[:,IX[b]]=1;return W
def chain(u,names,start=.12):
    k=len(names);W=np.zeros((len(u),len(BONES)));x=np.clip((u-start)/(1-start),0,1)*k
    pts=['head']+names
    for i in range(len(u)):
        a=min(int(x[i]),k-1);t=x[i]-a;t=t*t*(3-2*t);W[i,IX[pts[a]]]+=1-t;W[i,IX[pts[a+1]]]+=t
    return W
def decimate_blender(m,region,targets):
    """collapse decimation inside Blender, one body region at a time so hands and face keep their detail"""
    import bpy
    from scipy.spatial import cKDTree
    v,f=m['v'],m['f'];kd=cKDTree(m['v']);reg0=region
    for r,t in targets:
        reg=reg0[kd.query(v)[1]]==r;cur=(reg[f].sum(1)>=2).sum()
        pass
        if cur<=t:continue
        bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('b');me.from_pydata(v.tolist(),[],f.tolist());ob=bpy.data.objects.new('b',me);bpy.context.collection.objects.link(ob)
        ob.vertex_groups.new(name='k').add(np.where(~reg)[0].tolist(),1.,'REPLACE')
        d=ob.modifiers.new('d','DECIMATE');d.ratio=(len(f)-cur+t)/len(f);d.vertex_group='k';d.invert_vertex_group=True;d.vertex_group_factor=1000.
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles()
        v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);f=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
    return v,f
def build(n):
    t0=time.time();P=Person(CHARS[n]);K=LOOK[n];J=P.J
    log=lambda *a:print(f'{time.time()-t0:5.0f}s',*a,flush=True)
    H=J['head'];HV=A(*H)
    # extra bone rest positions
    for s,b in((1,'hairL'),(-1,'hairR')):
        for i,p in enumerate([(.17,.05,.27),(.27,.085,.27),(.35,.11,.20)]): J[f'{b}{i+1}']=H+np.array(p)*[s,1,1]
    for i,p in enumerate([(0,.17,.26),(0,.27,.22),(0,.33,.13)]): J[f'hairB{i+1}']=H+np.array(p)
    for i,p in enumerate([(0,.185,.405),(0,.30,.445),(0,.42,.42),(0,.51,.34)]): J[f'tail{i+1}']=H+np.array(p)
    hp=J['hips']
    for b,p in(('skirtF',(0,-.10,.07)),('skirtB',(0,.10,.07)),('skirtL',(.11,0,.07)),('skirtR',(-.11,0,.07)),('shirtF',(0,-.12,.10)),('shirtB',(0,.12,.10))): J[b]=hp+np.array(p)
    J['root']=np.zeros(3);J['club']=np.zeros(3)
    # clothes first: the skin is carved to fit under them
    o=outfit(n,P);T0,L=o['top'][0],o['L'];ua=J['upperarm.L']
    def tcut(p):
        d=np.maximum(T0.cut(p,-.055),p[:,2]-(J['neck'][2]-.012))
        if not T0.sl:q,t,r=T0.tq(p);d=np.maximum(d,np.minimum(t+.030,.10-r))
        return d
    lcut=lambda p:np.maximum(np.maximum(L.end-p[:,2],p[:,2]-L.waist-(.05 if n=='nalu' else 0)),np.abs(p[:,0])-.235)
    wear=[(T0.solid,tcut,.010),(L.solid,lcut,.010)]
    sz=o['sockz'];ft=J['foot.L'];sr=lambda p:np.sqrt((np.abs(p[:,0])-ft[0])**2+(p[:,1]-ft[1])**2)
    if n!='mika':wear.append((lambda p:sr(p)-.050*max(1,P.c.get('limb',1)),lambda p:np.maximum(np.maximum(p[:,2]-sz-.004,.07-p[:,2]),sr(p)-.14),0.))
    P.wear=wear;log('clothes');pickle.dump(None,open(os.devnull,'wb'))
    # body
    m=part(P.skin,[-.80,-.36,-.0],[.80,.32,H[2]+.55],.0042,90000);log('body sculpt',len(m['f']))
    v=m['v'];hd=np.maximum(sstep(.10,.03,np.linalg.norm(v-(J['hand.L']+J['middle1.L'])/2,axis=1)-.10),sstep(.10,.03,np.linalg.norm(v-(J['hand.R']+J['middle1.R'])/2,axis=1)-.10))
    cov=P.covered(v.astype(F));rg=np.full(len(v),2);rg[hd>.3]=1;up=v[:,2]>H[2]+.005;rg[up]=np.where((v[:,1]<.05)&(v[:,2]<H[2]+.34),0,3)[up];rg[cov|(v[:,2]<.09)]=4
    def tally(f,rg):return {k:int((rg[f]==k).all(1).sum()) for k in range(5)}
    v,f=decimate_blender(m,rg,[(4,320),(3,620),(2,1050),(1,3000),(0,2900)]);log('body',len(f));nr=grad(P.skin,v,.0026);_hd=np.maximum(sstep(.10,.03,np.linalg.norm(v-(J['hand.L']+J['middle1.L'])/2,axis=1)-.10),sstep(.10,.03,np.linalg.norm(v-(J['hand.R']+J['middle1.R'])/2,axis=1)-.10));_b=grad(P.skin,v,.013);nr=nr*_hd[:,None]+_b*(1-_hd)[:,None];nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9;nr,_hk=facen(P,v,nr);body=fin(dict(v=v,f=f,n=nr),K['skin'],K['st']);
    body['tint'][_hk>.3]=[*K['st'][:3],.0157]                                      # the face ignores hair shadows
    # warm palms, knuckles, ears and nose tip a touch
    sk=hexc(K['skin']);r=np.exp(-(np.linalg.norm(v-(HV+[0,P.front(0,P.c.get('nosez',.142))-.03,P.c.get('nosez',.142)]),axis=1)/.034)**2)
    body['col']=sk*(1-.35*r[:,None])+hexc(K['blush'])*.35*r[:,None]
    KW=allweights(P);body['w']=fingerw(P,v,smoothw(body,skinw(P,KW,v),2))
    # face
    fm,fmo,es=Fc.build(P,K);fm['w']=one(fm['v'],'head');log('face',len(fm['f']))
    q=v-H;bm={}
    for e in es:
        if e=='neutral' or e.startswith('look'):continue
        d=(Fc.jawmove(q,es[e],K)-Fc.jawmove(q,es['neutral'],K))*sstep(H[2]-.02,H[2]+.02,v[:,2])[:,None];bm[e]=d*(np.abs(v[:,0:1])<.26)
    # hair + hat
    hair=[];st=None
    for a,tag in HAIR[n](P):
        if tag=='stache': st=a;a['w']=one(a['v'],'head');continue
        a['w']=one(a['v'],'head') if tag=='scalp' else chain(a['u'],[f'{tag}{i}' for i in((1,2,3,4) if tag=='tail' else (1,2,3))]);a.pop('u',None);hair.append(a)
    hair=join(hair);log('hair',len(hair['f']))
    hat=None
    if n in HAT: hat=join([a for a,_ in HAT[n](P)]);hat['w']=one(hat['v'],'head');log('hat',len(hat['f']))
    # clothes
    T,tm,ex=o['top'];tm=fin(tm,'#ffffff',CLOTH if n in('nalu','kimo') else WHITE);tm=T.uv(tm);tm['w']=smoothw(tm,skinw(P,KW,tm['v'],'top'),3)
    ex=join(ex);ex['w']=smoothw(ex,skinw(P,KW,ex['v'],'top'),2)
    hem=T.zs[0];
    for a in(tm,ex):
        k=(1-sstep(hem+.02,hem+.12,a['v'][:,2]))*(.65 if n in('kimo','theo') else 0);fr=sstep(-.06,.06,-a['v'][:,1]);a['w']*=(1-k)[:,None];a['w'][:,IX['shirtF']]+=k*fr;a['w'][:,IX['shirtB']]+=k*(1-fr)
    bot=[]
    for kind,a in o['bottom']:
        a.pop('smooth',None)
        if kind=='legs':a['w']=smoothw(a,skinw(P,KW,a['v'],'legs'),3)
        else:
            x,y,z=a['v'].T;k=sstep(.56,.40,z) if False else np.clip((.555-z)/.17,0,1);an=np.arctan2(x,-(y-.004));W=np.zeros((len(x),len(BONES)));W[:,IX['hips']]=1-k
            for b,c in(('skirtF',0),('skirtL',np.pi/2),('skirtB',np.pi),('skirtR',-np.pi/2)): d=np.abs((an-c+np.pi)%(2*np.pi)-np.pi);W[:,IX[b]]=k*np.maximum(0,1-d/(np.pi/2))
            a['w']=W/W.sum(1,keepdims=True)
        bot.append(a)
    bot=join(bot);sh=o['shoes'];W=np.zeros((len(sh['v']),len(BONES)))
    for S,s in(('L',1),('R',-1)):
        k=sh['v'][:,0]*s>0;ty=J['toe.'+S][1];tt=sstep(ty+.045,ty-.02,sh['v'][:,1])*.9;sn=sstep(J['foot.'+S][2]+.015,J['foot.'+S][2]+.05,sh['v'][:,2]);W[k,IX['toe.'+S]]=(tt*(1-sn))[k];W[k,IX['shin.'+S]]=sn[k];W[k,IX['foot.'+S]]=(1-W[k,IX['toe.'+S]]-sn[k])
    sh['w']=W
    M=dict(Body=(body,bm),Face=(fm,fmo),Hair=(hair,None),Top=(tm,None),TopTrim=(ex,None),Bottom=(bot,None),Shoes=(sh,None))
    if hat:M['Hat']=(hat,None)
    if st is not None:
        q=st['v']-H;mo={}
        for e in es:
            if e=='neutral' or e.startswith('look'):continue
            c=np.clip(np.abs(q[:,0:1])/.09,0,1);up={'laugh':.012,'smile':.008,'shock':.010,'wince':.006,'smirk':.004,'sad':-.006}.get(e,0);mo[e]=np.c_[0*c,-.004*(up>0)*c,up*(.5+c)]
        M['Moustache']=(st,mo)
    if 'glove' in o: g=glove(P,'L',body);M['Glove']=(g,None)
    log({k:len(a[0]['f']) for k,a in M.items()},'total',sum(len(a[0]['f']) for a in M.values()))
    os.makedirs('build',exist_ok=True);pickle.dump(dict(M=M,J=J,tex=tex(n,T),n=n,c=CHARS[n]),open(f'build/{n}.pkl','wb'));return M,J
def export(n,anims=None,path=None,M=None):
    d=pickle.load(open(f'build/{n}.pkl','rb'));M=M or d['M'];J=d['J'];g=GLB();t=g.texture(d['tex']);mp,mt=g.material('plain'),g.material('cloth_tex',t)
    nodes={b:g.node(name=b.replace('.','_')) for b in BONES}
    for b in BONES:
        p=J[b]-(J[PAR[b]] if PAR[b] else 0);g.nodes[nodes[b]]['translation']=[float(p[0]),float(p[2]),float(-p[1])];ch=[nodes[c] for c in BONES if PAR[c]==b]
        if ch:g.nodes[nodes[b]]['children']=ch
    ib=np.tile(np.eye(4,dtype=np.float32),(len(BONES),1,1))
    for i,b in enumerate(BONES): p=J[b];ib[i,3,:3]=[-p[0],-p[2],p[1]]
    g.skins.append(dict(joints=[nodes[b] for b in BONES],skeleton=nodes['root'],inverseBindMatrices=g.acc(ib.reshape(-1,16),'MAT4',5126)))
    kids=[nodes['root']];mor={}
    for k,(m,mo) in M.items(): i=g.mesh(k,m,mt if k=='Top' else mp,True,mo);kids.append(g.node(name=k,mesh=i,skin=0));nodes['mesh:'+k]=kids[-1];mor[k]=list(mo or [])
    g.roots=[g.node(name=n,children=kids)]
    for a in anims or []:
        tr=[(nodes[b],p,x) for b,p,x in a['tracks']]
        for k,names in mor.items():
            if names and a.get('face'): tr.append((nodes['mesh:'+k],'weights',np.array([[f.get(e,0.) for e in names] for f in a['face']]).reshape(-1)))
        g.anim(a['name'],a['t'],tr)
    g.save(path or f'public/models/{n}.glb',dict(character=n));return g
if __name__=='__main__':
    os.makedirs('public/models',exist_ok=True)
    for n in sys.argv[1:]: build(n);export(n)
