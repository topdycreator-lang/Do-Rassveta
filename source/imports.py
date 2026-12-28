from pathlib import Path
import re
G=Path(__file__).resolve().parents[1]/'game'
for path in (G/'assets').rglob('*.import'):
    a=path.read_text();b=a
    if path.parent.name in ['materials','bakes']:
        b=re.sub('mipmaps/generate=false','mipmaps/generate=true',b)
        if 'mask' not in path.name and 'layout' not in path.name:
            b=re.sub('compress/mode=0','compress/mode=2',b)
        if '_normal.' in path.name:
            b=b.replace('compress/normal_map=0','compress/normal_map=1')
        b=b.replace('detect_3d/compress_to=1','detect_3d/compress_to=0')
    if path.name.endswith('glb.import'):
        b=b.replace('meshes/create_shadow_meshes=false','meshes/create_shadow_meshes=true')
    if b!=a:path.write_text(b)
