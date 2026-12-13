"""Read only the archived simulation evidence used by the films. Check digests before use."""
from pathlib import Path
import io,hashlib,json,zipfile
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation as Rotation
from validate import poses
ROOT=Path(__file__).resolve().parents[1]
# Optional archive audit. The included recording extracts are ready for a normal rebuild.
import os
STUDIO=Path(os.environ.get('AISLE_STUDIO_SOURCE',ROOT/'inputs')).expanduser().resolve()
ENV=STUDIO/'docs/product/aisle-studio/environment'
ARCHIVE=ENV/'skill-qualification/nano/release-3'
LOW=ENV/'experiment-verification/nano-dim-oak'
CACHE=ROOT/'assets/recordings'
def sha(path):
    with open(path,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(path):return json.loads(path.read_bytes())
def prepare():
    if not (ARCHIVE/'evidence.zip').is_file():
        raise SystemExit('Optional source audit requires the full R3 archive. Set AISLE_STUDIO_SOURCE to its Studio checkout. For the normal build use assets/recordings as supplied.')
    CACHE.mkdir(parents=True,exist_ok=True)
    capture=read(STUDIO/'media/nano-three-cubes.json')
    assert sha(STUDIO/'media/nano-three-cubes-3x.mp4')==capture['movie_sha256'] and capture['provider']=='codex'
    assert capture['requested']==['red','green','blue']
    assert capture['physics_ticks']==capture['wheel_supported_ticks']==33462
    for key,v in capture['cubes'].items():
        assert v['passed'] and v['table_contact_tail_ticks']==100
    survey=read(STUDIO/'media/beginner-walkthrough.json')
    assert survey['simulation_outcome']['task_success'] and survey['simulation_outcome']['physics_ticks']==6988
    m=read(LOW/'comparison.json')
    assert not m['baseline']['task_success'] and m['candidate']['task_success']
    assert m['baseline']['sampled_layout_file_sha256']==m['candidate']['sampled_layout_file_sha256']
    for obs in m['recorded_observation']['images'].values():
        assert sha(LOW/obs['image'])==obs['sha256'] and obs['oak_value_percentiles_10_50_90'][1]==78
    assert sha(ARCHIVE/'evidence.zip')==(ARCHIVE/'archive-sha256.txt').read_text().strip().split()[0]
    assert read(ARCHIVE/'controller.json')['model_hash']==sha(STUDIO/'data/adora_nano/adora_nano.urdf')
    a=zipfile.ZipFile(ARCHIVE/'evidence.zip')
    results=[json.loads(a.read(f'case-{i:03}/result.json'))for i in range(50)]
    failed=[i for i,r in enumerate(results)if not r['task_success']]
    assert failed==read(ARCHIVE/'verification.json')['failed_cases']==[22,25,40,49]
    assert len(set(r['seed'] for r in results))==50
    assert sum(r['physics_ticks']for r in results)==1390552
    r=results[22]
    green=r['cubes']['green']
    assert abs(1000*(green['required_table_inset_m']-green['nearest_table_edge_m'])-8.76)<.005
    assert results[25]['physics_ticks']==24304 and results[25]['wheel_supported_ticks']==24303
    # Recreate the right wrist's change of viewpoint from two encoder snapshots.
    # Interpolation follows the archived target trajectory with residual corrections at the ends.
    snap=[]
    for tick in (20182,20422):
        z=np.load(io.BytesIO(a.read(f'case-022/release-observations/{tick:06}.npz')),allow_pickle=False)
        assert z['stamp_ns']==tick*10000000
        snap.append(z['encoders'].astype('float64'))
        for view in ('head','left_wrist','right_wrist'):
            Image.fromarray(z[view]).save(CACHE/f'022-{tick}-{view}.png')
    targets=np.frombuffer(a.read('case-022/motor-targets.f64'),'<f8').reshape(-1,17)
    assert len(targets)==r['physics_ticks']+1
    clip=targets[20182:20423].copy()
    # The gripper actuator target is different from the measured finger opening under load.
    u=np.linspace(0,1,len(clip))[:,None]
    clip+=(1-u)*(snap[0]-clip[0])+u*(snap[1]-clip[-1])
    for idx in (0,1):assert np.allclose(clip[idx*240],snap[idx])
    fk=poses(clip)
    gripper=fk['left_wrist_housing']
    p=(gripper@np.array([.009224,.00125,-.11,1]))[:,:3]+[0,0,.03429]
    zero=poses(np.zeros((1,17)))['left_wrist_housing'][0,:3,:3]
    rot=Rotation.from_matrix(gripper[:,:3,:3]@zero.T).as_euler('xyz')
    np.savez_compressed(CACHE/'022.npz',angles=clip,center=p,orient=rot,
       final=np.array([r['cubes'][c]['final_position_m']for c in ('red','green','blue')]),
       ticks=targets[20000:21540,10:15],failed=failed,passed=[r['task_success'] for r in results])
    print('Checked three-cube capture, survey result, low-light stills, 50 archived cases and R3 robot hash.')
    print('022  /  wrist move, encoder to encoder',len(clip),'samples. Green centre',round(green['nearest_table_edge_m']*1000,4),'mm')
if __name__=='__main__':prepare()
