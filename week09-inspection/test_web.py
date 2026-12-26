"""選用測試。安裝 playwright 及 Chromium 後，執行 python test_web.py。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from build import ROOT,generate
import argparse,json
ap=argparse.ArgumentParser()
ap.add_argument('--chrome',default=None)
ap.add_argument('--url',default=(ROOT/'index.html').as_uri())
opts=ap.parse_args()
expected=json.loads(generate()['assets/catalog.js'].split(' = ',1)[1].rstrip(';\n'))
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=opts.chrome,args=['--disable-gpu'])
    win=browser.new_page()
    win.on('pageerror',lambda e:errors.append(str(e)))
    win.set_default_timeout(4500)
    win.set_default_navigation_timeout(50000)
    def check_width():
        assert win.evaluate('document.documentElement.scrollWidth<=innerWidth'),win.url
    for w in (1360,1024,768,390,320):
        win.set_viewport_size({'width':w,'height':880})
        win.goto(opts.url)
        win.locator('a.row').first.wait_for()
        check_width()
        assert win.locator('a.row b').all_text_contents()==[x['id'] for x in expected]
        assert win.locator('.group').count()==len(set((r['date'],r['model']) for r in expected))
        assert win.locator('.group').count()==win.locator('.headrow').count()
        win.fill('#q','不存在')
        assert win.locator('a.row').count()==0
        win.click('#clear')
        win.select_option('#job','many')
        assert win.locator('a.row').count()==sum(len(r['jobs'])>1 for r in expected)
        win.click('#clear')
        win.select_option('#model','A01')
        assert win.locator('a.row').count()==sum(r['model']=='A01' for r in expected)
        win.click('#clear')
        for r in expected:
            win.fill('#q',r['id'])
            assert win.locator('a.row').count()==1
            win.locator('a.row').click()
            assert win.url.endswith('/cases/'+r['id']+'.html')
            check_width()
            win.click('button[type=submit]')
            assert win.locator('#result').is_hidden()
            win.check('input[value="沒有列管待辦"]')
            if r['jobs']:
                win.click('button[type=submit]')
                assert '漏選' in win.inner_text('#feedback')
                for job in r['jobs']:
                    win.check(f'input[value="{job}"]')
                assert not win.is_checked('input[value="沒有列管待辦"]')
            win.click('button[type=submit]')
            assert '答對' in win.inner_text('#feedback')
            assert r['length'] in win.inner_text('#text')
            assert win.locator('#result details').count()==3
            assert all(v in win.inner_text('#result') for v in r['jobs'])
            check_width()
            win.click('button[type=reset]')
            assert win.locator('#result').is_hidden()
            win.click('.btm a[href*="#catalog"]')
            win.locator('#q').wait_for()
        print(w,'px OK',len(expected),'cases')
    assert not errors,errors
    browser.close()
