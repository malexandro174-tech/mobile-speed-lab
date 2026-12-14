"""Re-run the paired, isolated Lighthouse measurements against the local demo only."""
from pathlib import Path
import hashlib, json, os, statistics, subprocess, tempfile
ROOT=Path(__file__).resolve().parents[1]
def measure(page, number, tmp):
    dest=tmp/f'{page}-{number}.json'
    subprocess.run([os.environ.get('LIGHTHOUSE','lighthouse'),
        f'http://127.0.0.1:8831/{page}/','--only-categories=performance',
        '--output=json','--output-path='+str(dest),'--quiet',
        '--chrome-flags='+os.environ.get('LAB_FLAGS','--headless --disable-gpu')], check=True)
    data=json.loads(dest.read_text())
    assert not data.get('runtimeError'),data.get('runtimeError')
    a=data['audits']
    settings=data['configSettings']
    setup={k:settings[k] for k in ('formFactor','throttlingMethod','throttling','screenEmulation')}
    setup.update(lighthouse=data['lighthouseVersion'],browser=data['environment']['hostUserAgent'])
    requests=a['network-requests']['details']['items']
    if any((req.get('statusCode') or 0)>=400 for req in requests): raise ValueError('resource error')
    metrics=dict(score=round(data['categories']['performance']['score']*100),
        lcp_ms=round(a['largest-contentful-paint']['numericValue']),
        fcp_ms=round(a['first-contentful-paint']['numericValue']),
        cls=round(a['cumulative-layout-shift']['numericValue'],5),
        bytes=int(a['total-byte-weight']['numericValue']),requests=len(requests))
    print(number,page,metrics,flush=True)
    return setup,dict(pair=number,version=page,**metrics,resources=[
        dict(path=r['url'].replace('http://127.0.0.1:8831',''),bytes=r['transferSize'],status=r.get('statusCode')) for r in requests])
def run():
    output=ROOT/'metrics'
    output.mkdir(exist_ok=True)
    records=[]
    with tempfile.TemporaryDirectory() as td:
        for i in range(1,6):
            for page in (['before','after'] if i%2 else ['after','before']):
                setup,sample=measure(page,i,Path(td))
                if records: assert setup==first
                else: first=setup
                records.append(sample)
    medians={k:{m:statistics.median(r[m] for r in records if r['version']==k)
        for m in ['lcp_ms','fcp_ms','cls','score','bytes','requests']} for k in ['before','after']}
    print(medians)
    inputs={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
        for d in ('assets','before','after') for p in sorted((ROOT/d).iterdir()) if p.is_file()}
    (output/'lighthouse.json').write_text(json.dumps(dict(profile=first,medians=medians,runs=records,sha256=inputs),indent=2)+'\n')
if __name__=='__main__':run()
