import sys,json;sys.argv=['x'];exec(open('/tmp/wall/wall.py').read().split("L=lambda")[0].replace("base=Image.open(SRC).convert('RGB'); K=base.width/1280","K=1"))
from PIL import Image
LG='/home/claude/moatazsayed-ai.github.io/new/city/p/logos/'
L=lambda n:Image.open(LG+n).convert('RGBA')
SPEC=json.load(open('/tmp/shots/spec.json'))
for n,items in SPEC.items():
  img=Image.open(f'/tmp/shots/{n}.jpg').convert('RGB')
  for s in items: img=place(img,L(s['logo']),s['quad'],s.get('glow',.5),s.get('alpha',.92),tuple(s['tint']) if s.get('tint') else None,s.get('inset',.12))
  img.save(f'/tmp/shots/out_{n}.jpg',quality=90)
