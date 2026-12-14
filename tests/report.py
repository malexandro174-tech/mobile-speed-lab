"""Verify the comparison UI on the published desktop and mobile layouts."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROME_PATH'),args=['--disable-dev-shm-usage','--disable-gpu'])
    for width,height in [(1440,1000),(390,844),(320,620),(940,900)]:
        page=browser.new_page(viewport=dict(width=width,height=height))
        page.set_default_timeout(5000)
        page.goto('http://127.0.0.1:8831/')
        page.evaluate('document.fonts.ready')
        for image in page.locator('img').all():
            image.scroll_into_view_if_needed()
            image.evaluate('img=>img.decode()')
        assert page.evaluate('document.documentElement.scrollWidth')==width
        assert page.locator('tbody tr').count()==5
        page.evaluate('window.scrollTo(0,0)')
        if width==1440: page.screenshot(path=str(ROOT/'docs'/'overview.jpg'),quality=92)
        page.click('[data-size="390"]')
        assert page.locator('#view.mobile').count()==1
        page.locator('.range').press('Home')
        assert page.locator('.range').input_value()=='0'
        page.locator('.range').press('End')
        assert page.locator('.range').input_value()=='100'
        page.click('[data-size="1440"]')
        assert not page.locator('#view.mobile').count()
        page.click('summary')
        page.click('header a')
        assert page.locator('details[open]').count()==1
        for anchor in page.locator('a').all():
            href=anchor.get_attribute('href')
            if not href.startswith(('https://','#')):
                assert (ROOT/href).exists(),href
        page.close()
        print('report',width,'ok',flush=True)
    browser.close()
