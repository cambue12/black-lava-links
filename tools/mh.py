import numpy as np, json, os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'base_mesh/')
def load():
    V=[];F=[];G=[];g=None
    for l in open(R+'base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f': F.append([int(x.split('/')[0])-1 for x in p[1:]]); G.append(g)
    V=np.array(V); V=np.c_[V[:,0],-V[:,2],V[:,1]]  # z-up, faces -y
    sk=json.load(open(R+'default.mhskel')); W=json.load(open(R+'default_weights.mhw'))['weights']
    return V,F,np.array(G),sk,W
