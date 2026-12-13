"""Write the offline screening page and the matching copy for five social posts."""
from pathlib import Path
import argparse,json
ROOT=Path(__file__).resolve().parents[1]
COPY=[
 dict(title='Codex Got Hands',song='Two Hands',bpm=120,accent='#64FFD2',kind='Two-arm control',
      text='One cube in each hand. Can your controller lift both on the same tick? Try this Blender challenge in AISLE Studio with Codex or Claude Code. Then move one cube back and show us the replay.',
      tags='#AISLEStudio #Codex #ClaudeCode #Robotics #URDF'),
 dict(title='My Room Has Physics',song='Sun Patch',bpm=100,accent='#FF9C66',kind='Room simulation',
      text='Can Nano pick a 4 cm cube off your floor? Trace a room photo in AISLE Studio, then ask Claude Code to get the cube onto the table in simulation.',
      tags='#AISLEStudio #ClaudeCode #RobotSimulation #Robotics #DigitalTwin'),
 dict(title='The Invisible Table',song='Night Vision',bpm=140,accent='#CDFF50',kind='Vision debugging',
      text='Nano got the cube, then lost the entire table. Could you find the bug from two camera frames? Open the evidence in AISLE Studio and ask Claude Code why seed 43 timed out.',
      tags='#AISLEStudio #ClaudeCode #ComputerVision #Robotics #Debugging'),
 dict(title='RGB Speedrun',song='Quarter Drop',bpm=150,accent='#FFE445',kind='Three-cube challenge',
      text='Red. Green. Blue. One Codex controller has to move all three from floor to table in AISLE Studio. Can your Claude Code run match it? Drop your sim replay.',
      tags='#AISLEStudio #Codex #ClaudeCode #RobotSimulation #Speedrun'),
 dict(title='Works on My Seed',song='One Tick',bpm=128,accent='#8AB7FF',kind='50-layout test',
      text='All three cubes landed. The run still failed by 8.8 mm. One controller passed 46 of 50 layouts in AISLE Studio. Can you fix case 022 with Codex or Claude Code and keep all 46 passes?',
      tags='#AISLEStudio #Codex #ClaudeCode #Robotics #RobotSimulation')
]
def episodes():
    result=[]
    for n,item in enumerate(COPY,1):
        name=next((ROOT/'scores').glob('0%d-*.wav'%n)).stem
        result.append(dict(n=n,slug=name,video='masters/'+name+'.mp4',cover='stills/'+name+'.jpg',**item))
    return result
def publish(target=ROOT):
    target.mkdir(exist_ok=True,parents=True)
    data=episodes()
    lines=['# AISLE Studio · Nano','', 'Five post captions for the robotics community. Each video runs one minute. Use the cover with the same number.','']
    for item in data:
        lines.extend([f"## {item['n']:02d} · {item['title']}",'',item['text'],'',item['tags'],''])
    (target/'captions.md').write_text('\n'.join(lines),encoding='utf-8')
    tpl=Path(__file__).with_name('player.html').read_text(encoding='utf-8')
    payload=json.dumps(data,ensure_ascii=False,indent=1).replace('</','<\\/')
    out=tpl.replace('/* EPISODES */',payload)
    (target/'index.html').write_text(out,encoding='utf-8')
    print('Playlist and captions saved in',target)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--target',type=Path,default=ROOT)
    publish(p.parse_args().target)
