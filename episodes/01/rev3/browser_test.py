"""Smoke-test local review page, audio selection and offline archive. Optional Playwright dependency."""
from playwright.sync_api import sync_playwright
import os,hashlib,zipfile,sys
from pathlib import Path
B=Path(__file__).parent.resolve()/'build'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    page=b.new_page(viewport={'width':390,'height':844})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/',wait_until='networkidle')
    page.screenshot(path=str(B/'mobile.png'))
    assert page.locator('video').get_attribute('src')=='summit-ja.mp4'
    for name in ['summit','tires','eight','pilot3']:
        page.locator(f'[data-key={name}]').click()
        for lng in ([''] if name=='pilot3' else ['ja','en']):
            if lng:page.locator(f'[data-lang={lng}]').click()
            page.wait_for_function("document.querySelector('video').readyState>=1",timeout=12000)
            page.evaluate('''async()=>{const v=document.querySelector('video'); v.currentTime=1;await v.play()}''')
            page.wait_for_function("document.querySelector('video').currentTime>1.25",timeout=8000)
            info=page.evaluate('''()=>{const v=document.querySelector('video');return [v.getAttribute('src'),v.videoWidth,v.videoHeight,v.duration,v.currentTime,document.body.scrollWidth,v.muted,v.webkitAudioDecodedByteCount,v.volume]}''')
            page.evaluate("document.querySelector('video').pause()")
            print(info,flush=True)
            title=name+('-'+lng if lng else '')
            assert info[0]==title+'.mp4'
            assert info[5]<=390 and not info[6] and info[8]>0
            assert (info[7]>0)==bool(lng)
            assert page.locator('#links .cta').get_attribute('href')==info[0]
            if title=='eight-en':page.screenshot(path=str(B/'mobile-en.png'))
    page.locator('[data-key=summit]').click()
    page.locator('[data-lang=ja]').click()
    page.wait_for_function("document.querySelector('video').readyState >= 1")
    for label,stamp in [('失敗',12),('成功',30),('AI対決',47)]:
        page.locator('#chapters button').filter(has_text=label).click(timeout=4000)
        page.wait_for_timeout(480)
        value=page.locator('video').evaluate('v=>v.currentTime')
        assert stamp<=value<stamp+3,(value,stamp)
        print(label,value,flush=True)
    with page.expect_download(timeout=20000) as download:
        page.locator('a.download').click()
    file=download.value.path()
    print('download',download.value.suggested_filename,file.stat().st_size,flush=True)
    with zipfile.ZipFile(file) as z:
        assert z.testzip() is None
        assert not [f for f in z.namelist() if '.local/' in f or '.venv/' in f]
        for f in [f'{k}-{l}.mp4' for k in ['summit','eight','tires'] for l in ['ja','en']]+['pilot3.mp4']:
            assert hashlib.sha256(z.read(f)).digest()==hashlib.sha256((B/f).read_bytes()).digest()
        assert 'source/episodes/01/rev3/traction.py' in z.namelist()
        assert len([s for s in z.namelist() if s.endswith('.srt')])==12
    page.set_viewport_size({'width':1366,'height':900})
    page.goto('http://127.0.0.1:3000/?preview=1#en',wait_until='networkidle')
    assert page.locator('video').get_attribute('src')=='summit-en.mp4'
    page.screenshot(path=str(B/'desktop.png'))
    assert not errors,errors
    b.close()
