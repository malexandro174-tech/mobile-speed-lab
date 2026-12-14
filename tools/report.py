"""Write the public report from the saved evidence, verifying the measured build first."""
from pathlib import Path
import json, hashlib, html
from statistics import median
root=Path(__file__).resolve().parents[1]
load=lambda file:json.loads((root/file).read_text())
d=load('metrics/lighthouse.json')
for path,digest in d['sha256'].items():
    assert hashlib.sha256((root/path).read_bytes()).hexdigest()==digest, 'Repeat measurements for '+path
a,b=d['medians']['before'],d['medians']['after']
ui=load('metrics/ui.json')
assert len(ui)==5 and all(x['same_geometry'] and x['both_passed'] for x in ui)
assert len(d['runs'])==10
for v in ('before','after'):
    for key,value in d['medians'][v].items():
        assert value==median(r[key] for r in d['runs'] if r['version']==v)
def sec(n):return f'{n/1000:.2f}'.replace('.',',')
def size(n):return f'{n/1000:,.0f}'.replace(',',' ')
html=(root/'tools/report.html').read_text()
rows=''
for i in range(1,6):
    x,y=[next(r for r in d['runs'] if r['version']==v and r['pair']==i) for v in ['before','after']]
    rows+=f"<tr><th>0{i}</th><td>{x['lcp_ms']}</td><td>{y['lcp_ms']}</td><td>{x['score']} / {y['score']}</td></tr>"
items={'l1':sec(a['lcp_ms']),'l2':sec(b['lcp_ms']),'f1':sec(a['fcp_ms']),'f2':sec(b['fcp_ms']),
    's1':a['score'],'s2':b['score'],'b1':size(a['bytes']),'b2':size(b['bytes']),
    'c1':str(a['cls']).replace('.',','),'c2':str(b['cls']).replace('.',','),
    'saved':sec(a['lcp_ms']-b['lcp_ms']),'bw':round(100*(1-b['bytes']/a['bytes'])),
    'ratio':round(b['lcp_ms']*100/a['lcp_ms'],2),'rows':rows,
    'imgA':size((root/'assets/bridge.jpg').stat().st_size),'imgB':size((root/'assets/bridge-800.webp').stat().st_size)}
for k,v in items.items():html=html.replace('[['+k+']]',str(v))
assert '[[' not in html
(root/'index.html').write_text(html)
