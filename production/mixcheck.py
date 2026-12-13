"""Confirm a 60 s Blender mix from a stand-alone file matches the stereo master."""
import numpy as np
import soundfile as sf
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def compare(ep):
    ref,hz=sf.read(next((ROOT/'scores').glob('0%d-*.wav'%ep)),dtype='float32')
    mix,hz2=sf.read(ROOT/f'.work/proof/embedded{ep}.wav',dtype='float32')
    assert hz==hz2==48000 and len(ref)==2880000 and len(ref)<=len(mix)<=len(ref)+2048
    differences=float(abs(ref-mix[:len(ref)]).max())
    assert differences<2.e-6,(ep,differences)
    pad=len(mix)-len(ref)
    if pad:assert abs(mix[len(ref):]).max()<.001
    path=ROOT/f'.work/logs/packed{ep}.json'
    result=json.loads(path.read_text())
    result.update(dict(wav_mix_max_error=differences,mix_padding_samples=pad))
    path.write_text(json.dumps(result,indent=2)+'\n')
    print('Episode',ep,'embedded score verified for',len(ref),'samples per channel')
if __name__=='__main__':
    for ep in list(map(int,sys.argv[1:])) or range(1,6):compare(ep)
