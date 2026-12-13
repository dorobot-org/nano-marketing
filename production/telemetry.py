"""Small arrays for kinetic captions, evaluated from the URDF and film, in metres."""
from validate import *
def inspect(ep):
    motion=json.loads((ROOT/'assets'/f'motion{ep}.json').read_text())
    q=np.array([r['q'] for r in motion['frames']])
    poses3=poses(q);out={}
    for side in ('left','right'):
        mt=[]
        for c in ('finger_a','finger_b'):
            key=side+'_'+c
            v=np.load(ROOT/'assets/nano'/f'{key}.npz')['vertices']
            t=poses3[key]
            low=(t[:,2,:3]@v.T).min(1)+t[:,2,3]+.03429
            assert low.min()>=-.0001
            mt.append(low)
        out[side]=np.minimum(*mt)
    np.savez_compressed(ROOT/'assets'/f'clearance{ep}.npz',**out)
if __name__=='__main__':
    for k in (list(map(int,sys.argv[1:])) or range(1,6)):inspect(k)
