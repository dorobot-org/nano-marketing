"""Flatten composite overlaps for Blender's 3D text tessellator."""
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.subset import Options,Subsetter
from pathlib import Path
root=Path(__file__).resolve().parents[1]
fonts=root/'inputs/fonts'
out=root/'assets/nano'
out.mkdir(parents=True,exist_ok=True)
for f in ['Roboto-Bold.ttf','RobotoMono-Regular.ttf']:
    font=TTFont(fonts/f)
    opts=Options();opts.layout_features=[];opts.name_IDs=['*']
    sub=Subsetter(opts);sub.populate(unicodes=range(32,127));sub.subset(font)
    removeOverlaps(font)
    for i in font['name'].names:
        if i.nameID in [1,4,6]:
            title='NanoLabLettering'+('Mono'if 'Mono' in f else 'Sans')
            i.string=title.encode(i.getEncoding())
    font.save(out/f)
