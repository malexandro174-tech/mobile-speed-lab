"""End-to-end regression test for the two local catalogue builds."""
import io,json,os,tempfile
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs'
OUT.mkdir(exist_ok=True)
def exercise(browser, width, height, version):
    p=browser.new_page(viewport=dict(width=width,height=height),device_scale_factor=1)
    p.set_default_timeout(5000)
    errors=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.on('response',lambda r: errors.append(r.status) if r.status>=400 else None)
    p.goto(f'http://127.0.0.1:8831/{version}/')
    p.evaluate('document.fonts.ready')
    for img in p.locator('img').all():
        img.scroll_into_view_if_needed()
        img.evaluate('e=>e.decode()')
    p.evaluate('window.scrollTo(0,0)')
    assert p.evaluate('document.documentElement.scrollWidth')==width
    geometry=p.locator('header, h1, .action, img, dl, article, form, select, footer').evaluate_all(
        'els=>els.map(e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})')
    shot=Image.open(io.BytesIO(p.screenshot(full_page=True))).convert('RGB')
    if width in (390,1440):
        shot.save(OUT/f'{version}-{width}.jpg',quality=91,subsampling=0,optimize=True)
    if width<=800:
        p.click('#menu')
        assert p.locator('nav').is_visible()
        p.keyboard.press('Escape')
        assert not p.locator('nav').is_visible()
        p.click('#menu')
    p.click('nav [href="#components"]')
    assert p.url.endswith('#components')
    for group,n in [('move',1),('lift',2),('all',3)]:
        p.click(f'[data-filter="{group}"]')
        assert p.locator('article:visible').count()==n
    p.click('.data .action')
    p.click('form button')
    assert p.locator('form:invalid').count()==1
    assert not p.locator('#download').is_visible()
    p.select_option('#span','16')
    p.select_option('#height','12')
    p.click('form button')
    assert '16 м, высота подъёма 12 м' in p.inner_text('output')
    with p.expect_download() as grab:
        p.click('#download')
    file=grab.value
    assert file.suggested_filename=='rigel.txt'
    assert p.inner_text('output') in file.path().read_text(encoding='utf-8-sig')
    p.select_option('#span','24')
    assert not p.locator('#download').is_visible()
    assert not errors,errors
    p.close()
    return shot,geometry
if __name__=='__main__':
    runs=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROME_PATH'),args=['--disable-dev-shm-usage','--disable-gpu'])
        for w,h in [(390,844),(1440,930),(320,640),(768,1024),(1024,768)]:
            (a,ga),(b,gb)=[exercise(browser,w,h,v) for v in ('before','after')]
            assert ga==gb and a.size==b.size,(w,ga,gb)
            delta=sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3
            assert delta<3,delta
            runs.append(dict(width=w,height=h,regions=len(ga),same_geometry=True,mean_abs_rgb_delta=round(delta,4),both_passed=True))
            print(runs[-1],flush=True)
        browser.close()
    (ROOT/'metrics'/'ui.json').write_text(json.dumps(runs,indent=2)+'\n')
