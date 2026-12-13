"""Preserve AISLE Studio's URDF and CAD surfaces. Assign finishes by connected component."""
from pathlib import Path
from xml.etree import ElementTree as ET
from hashlib import sha256
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROOT=Path(__file__).resolve().parent.parent
ASSET=ROOT/'inputs/data/adora_nano'
CACHE=ROOT/'assets/nano'
CACHE.mkdir(exist_ok=True,parents=True)
URDF=ASSET/'adora_nano.urdf'
doc=ET.parse(URDF)
print('Adora Nano',sha256(URDF.read_bytes()).hexdigest())
def category(name,rank,extent,center):
    """Finish large injection-molded covers, hinge bearings, fasteners and wiring separately."""
    a,b,c=sorted(extent)
    k=name.replace('left_','').replace('right_','')
    if k=='base_link':
        if rank in (0,1,2,7,11): return 'snow'
        if rank in (8,9):return ['kill','steel'][rank-8]
        if c>110:return 'graphite'
        if c<6 or (a<8 and c<25):return 'steel'
        return 'iron'
    if k=='base_cover':return 'graphite' if rank==0 else 'iron'
    if k.startswith('wheel'):return 'tyre' if rank==0 else 'steel'
    if k=='screen_frame':return 'carbon'
    if k=='screen_surface':return 'glass'
    if k=='head_mount':return 'snow' if rank in (0,4,5) else 'steel' if c<20 else 'graphite'
    if k=='head_pan':return 'blue' if rank in (1,2) else 'steel' if a<8 else 'iron'
    if k=='head_tilt':return ['snow','graphite','steel','steel','snow','snow','glass'][rank] if rank<7 else 'steel'
    if k=='shoulder':return 'iron' if rank in (0,1) else 'steel' if (a<6 and c<25) else 'graphite'
    if k=='wrist_cam':return ['graphite','iron','carbon'][min(rank,2)]
    if k.startswith('finger'):return 'tyre'
    if k=='wrist_housing' and rank in (0,2,5):return 'blue'
    if k=='upper_arm' and rank in (1,2):return 'orange'
    if k=='forearm' and rank==1 or k=='wrist_pitch' and rank==0 or k=='wrist_roll' and rank==1:return 'orange'
    if b>18 and c<38 and a<7: return 'iron' if c>25 else 'steel'
    if c<10: return 'steel'
    if c>60:return 'carbon'
    return 'graphite'
total=0
for link in doc.findall('link'):
    name=link.get('name')
    v=link.find('visual')
    if v is None: continue
    mesh=v.find('geometry/mesh')
    assert mesh.get('scale','1 1 1')=='1 1 1'
    assert not any(float(x) for field in v.find('origin').attrib.values() for x in field.split())
    path=ASSET/mesh.get('filename')
    data=np.fromfile(path,dtype='3f4,(3,3)f4,u2',offset=84)
    vs=data['f1'].reshape(-1,3)
    vertices,chosen,indices=np.unique(vs.round(6),return_index=True,return_inverse=True,axis=0)
    vertices=vs[chosen]
    tri=indices.reshape(-1,3)
    edges=coo_matrix((np.ones(indices.size,dtype='uint8'),(indices.flatten(),np.roll(tri,1,axis=1).flatten())),shape=(len(vertices),)*2)
    count,labels=connected_components(edges,directed=False)
    ranks=np.argsort(-np.bincount(labels),kind='stable')
    names=[]
    materials=np.zeros(count,dtype='int32')
    for r,i in enumerate(ranks):
        subset=vertices[labels==i]*1000
        material=category(name,r,np.ptp(subset,axis=0),subset.mean(0))
        if material not in names:names.append(material)
        materials[i]=names.index(material)
    assignments=materials[labels[tri[:,0]]]
    # The head visor is the forward panel of the outer camera shell.
    if name=='head_tilt':
        xyz=vertices[tri]
        f=xyz[:,:,0]*.300085+xyz[:,:,1]*.953912
        h=xyz[:,:,0]*.953912-xyz[:,:,1]*.300085
        assignments[(f.mean(1)>.01835)&(h.mean(1)>.021)] = names.index('glass')
    keep=(tri[:,0]!=tri[:,1])&(tri[:,0]!=tri[:,2])&(tri[:,1]!=tri[:,2])
    np.savez(CACHE/(name+'.npz'),vertices=vertices,tri=tri[keep].astype('int32'),mat=assignments[keep],names=np.array(names))
    total+=keep.sum()
    print(name,len(tri),keep.sum(),count,names)
print(total,'faces')
