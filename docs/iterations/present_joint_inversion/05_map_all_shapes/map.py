import json,cmath,csv
from pathlib import Path
r=Path('results/joint_inversion/2027-01-01_early_new')
read=lambda p:json.loads(p.read_text())
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1010" viewBox="0 0 1600 1010" font-family="sans-serif"><rect width="100%" height="100%" fill="#f6f8fa"/>']
def t(x,y,v,n=14,c='#17334a'):
 s.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{n}" font-weight="600">{v}</text>')
t(24,37,'160 geometries   /   2 noise draws each',28)
t(24,67,'F   Tuned fixed · 9',18,'#ac4500')
t(245,67,'J   Repaired joint · 7',18,'#8046ad')
t(485,67,'Q   Frequency only · 6',18,'#00756b')
t(780,67,'Digits show failed draws.   F01 = fixed failed twice.   Blank = all passed.',17)
counts=[0]*3
for a in read(r/'cases.json'):
 i=int(a['index']); k=i%4;x=20+i//4%20*78;y=110+k*225+i//80*96
 if i<4:t(22,y-7,['SMOOTH','CONCAVE STARS','NARROW NOTCHES','FINE LOBES'][i],16)
 p=[read(r/f'draw_{d}'/a['case_id']/'block.json')['paths'] for d in range(2)]
 b=[]
 for j,m in enumerate(['directstop_five','before_111','before_001']):
  ds=''.join(str(d) for d in range(2) if p[d][m]['scores']['failure'])
  counts[j]+=len(ds)
  if ds:b.append(('FJQ'[j]+ds,['#ac4500','#8046ad','#00756b'][j]))
 z=[complex(float(u),float(v))*a['radius']*cmath.exp(1j*a['rotation'])*315 for u,v in list(csv.reader(open(a['source'])))[1::3]]
 pts=' '.join(f'{x+38+w.real:.1f},{y+45-w.imag:.1f}' for w in z)
 bg,fg=('#ffebd5','#a64319') if b else ('white','#44677e')
 s.append(f'<rect x="{x}" y="{y}" rx="6" width="75" height="93" fill="{bg}"/><polygon points="{pts}" fill="{fg}"/>')
 t(x+4,y+14,i,12)
 for h,(v,c) in enumerate(b):t(x+3+h*24,y+89,v,12,c)
assert counts==[9,7,6]
t(23,999,'Centred outlines at common scale and recorded rotation   ·   Numbers are geometry IDs   ·   Highlighted shapes failed at least once   ·   1 January 2027')
Path(__file__).with_name('map.svg').write_text('\n'.join(s+['</svg>']))
