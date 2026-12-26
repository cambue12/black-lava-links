"""Small GLB writer: skinned meshes, morph targets, custom ink/tint attributes, baked animation."""
import numpy as np, json, struct
def lin(c):
    c=np.asarray(c,float);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
class GLB:
    def __init__(s): s.b=bytearray();s.bv=[];s.ac=[];s.meshes=[];s.nodes=[];s.mats=[];s.tex=[];s.img=[];s.skins=[];s.an=[];s.roots=[]
    def view(s,data,target=None):
        while len(s.b)%4: s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(data));
        if target: v['target']=target
        s.b+=data;s.bv.append(v);return len(s.bv)-1
    def acc(s,a,typ,ct,target=None,norm=False,mm=False):
        a=np.ascontiguousarray(a);d=dict(bufferView=s.view(a.tobytes(),target),componentType=ct,count=len(a),type=typ)
        if norm:d['normalized']=True
        if mm:d['min']=[float(x) for x in np.atleast_1d(a.min(0))];d['max']=[float(x) for x in np.atleast_1d(a.max(0))]
        s.ac.append(d);return len(s.ac)-1
    @staticmethod
    def yup(v): return np.c_[v[:,0],v[:,2],-v[:,1]].astype(np.float32)
    def mesh(s,name,m,mat,skinned=True,morphs=None):
        at=dict(POSITION=s.acc(s.yup(m['v']),'VEC3',5126,34962,mm=True),NORMAL=s.acc(s.yup(m['n']),'VEC3',5126,34962))
        N=len(m['v'])
        at['COLOR_0']=s.acc((np.c_[lin(m['col']),np.ones(N)]*65535+.5).astype(np.uint16),'VEC4',5123,34962,True)
        at['_TINT']=s.acc((np.clip(m['tint'],0,1)*255+.5).astype(np.uint8),'VEC4',5121,34962,True)
        at['_INK']=s.acc(m['ink'].astype(np.float32),'SCALAR',5126,34962)
        if 'uv' in m: at['TEXCOORD_0']=s.acc(m['uv'].astype(np.float32),'VEC2',5126,34962)
        if skinned:
            W=m['w'];i=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,i,1);w[w<.004]=0;w/=w.sum(1,keepdims=True);i=np.where(w>0,i,0)
            at['JOINTS_0']=s.acc(i.astype(np.uint8),'VEC4',5121,34962);at['WEIGHTS_0']=s.acc(w.astype(np.float32),'VEC4',5126,34962)
        p=dict(attributes=at,indices=s.acc(m['f'].astype(np.uint16 if N<65535 else np.uint32).reshape(-1),'SCALAR',5123 if N<65535 else 5125,34963),material=mat)
        d=dict(name=name,primitives=[p])
        if morphs:
            p['targets']=[dict(POSITION=s.acc(s.yup(v),'VEC3',5126,34962,mm=True)) for v in morphs.values()]
            d['weights']=[0]*len(morphs);d['extras']=dict(targetNames=list(morphs))
        s.meshes.append(d);return len(s.meshes)-1
    def texture(s,png):
        s.img.append(dict(bufferView=s.view(png),mimeType='image/png'));s.tex.append(dict(source=len(s.img)-1,sampler=0));return len(s.tex)-1
    def material(s,name,tex=None,double=False):
        m=dict(name=name,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1))
        if tex is not None:m['pbrMetallicRoughness']['baseColorTexture']=dict(index=tex)
        if double:m['doubleSided']=True
        s.mats.append(m);return len(s.mats)-1
    def node(s,**k): s.nodes.append(k);return len(s.nodes)-1
    def anim(s,name,times,tracks):
        """tracks: list of (node,path,array)"""
        ti=s.acc(times.astype(np.float32),'SCALAR',5126,mm=True);ch=[];sm=[]
        for n,pth,a in tracks:
            if pth=='rotation':out=s.acc(np.round(np.clip(a,-1,1)*32767).astype(np.int16),'VEC4',5122,norm=True)
            elif pth=='weights':out=s.acc(np.round(np.clip(a,0,1)*255).astype(np.uint8),'SCALAR',5121,norm=True)
            else:out=s.acc(a.astype(np.float32),f'VEC{a.shape[1]}',5126)
            sm.append(dict(input=ti,output=out,interpolation='LINEAR'))
            ch.append(dict(sampler=len(sm)-1,target=dict(node=n,path=pth)))
        s.an.append(dict(name=name,channels=ch,samplers=sm))
    def save(s,path,extras=None):
        j=dict(asset=dict(version='2.0',generator='black-lava-links/tools',extras=extras or {}),scene=0,scenes=[dict(nodes=s.roots)],nodes=s.nodes,meshes=s.meshes,accessors=s.ac,bufferViews=s.bv,buffers=[dict(byteLength=len(s.b))],materials=s.mats)
        if s.tex:j.update(textures=s.tex,images=s.img,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=33071)])
        if s.skins:j['skins']=s.skins
        if s.an:j['animations']=s.an
        t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4);b=bytes(s.b)+b'\0'*(-len(s.b)%4)
        open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(t)+len(b))+struct.pack('<II',len(t),0x4E4F534A)+t+struct.pack('<II',len(b),0x004E4942)+b)
