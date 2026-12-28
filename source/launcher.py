"""Original icon layers. 66 dp centre safe zone, generous overscan for launchers."""
from pathlib import Path
art = Path(__file__).resolve().parents[1] / 'game/assets/ui'
back = '<rect width="108" height="108" fill="#192b3c"/><path d="M0 27L62 13L108 38V108H0Z" fill="#30495d"/><path d="M62 13L108 38V108H62Z" fill="#22364c"/>'
window = 'M34 37l12-1.6v35L34 71zM49.5 35l23-3v10.5l-23 2.8zm0 14l23-2.6V70l-23 .4Z'
ledge = 'M29 73l48-1V76l-48 1Z'
snow = [(27,31,1.3),(58,24,1.55),(82,56,1.8),(44,84,1.25),(22,61,1.0),(29,47,.88),(68,81,.86)]
front = f'<path fill="#ffbe67" d="{window}"/><path fill="#e1eaef" d="{ledge}"/>' + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f3f6f7"/>' for x,y,r in snow)
mono = f'<path fill="#fff" d="{window}{ledge}"/>' + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"/>' for x,y,r in snow if r>1.3)
for name, shapes in {'foreground':front,'background':back,'monochrome':mono}.items():
    (art/('launcher_'+name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="432" height="432" viewBox="0 0 108 108">{shapes}</svg>\n')

