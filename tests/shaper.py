"""Run Playwright against only the actual Shaper ZIP, with no live platform calls."""
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
import sys
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
url = 'https://game.test/activity/example/'
webkit = os.environ.get('WEBKIT_BIN')
with ZipFile(next(root.glob('FC-*-Shaper.zip'))) as archive:
    assert not archive.testzip()
    files = {key: archive.read(key) for key in archive.namelist()}
    assert len(files) == len(archive.namelist())

photos = {k for k in files if k.startswith('images/players/')}
assert len(photos) == 200
assert all(re.fullmatch(r'images/players/(?:portraits/)?[\w.-]+\.(?:jpg|png|webp|jpeg)', k) for k in photos)
pixels = {k for k in files if k.startswith('images/pixel/')}
assert len(pixels)==20
assert all(k in ('index.html', 'style.css') or re.fullmatch(r'[a-z]+\.js', k) for k in files.keys()-photos-pixels)
html = files['index.html'].decode()
skills = re.search(r'id="colorbox-skill-usage">([^<]+)</script>', html)
assert set(json.loads(skills[1])['skills']) == {'colorbox-fullscreen-safe-top','colorbox-security-check-audit'}
assert not re.search(r'\son\w+=|<script>|javascript:', html, flags=re.I)
assert not any(b'credentials.json' in files[k] or b'nbaFCsave_test' in files[k] for k in files.keys()-photos-pixels)


def serve(route):
    target = route.request.url
    key = target[len(url):] or 'index.html'
    if not target.startswith(url) or key not in files:
        denied.append(target[:110])
        route.abort()
        return
    content = files[key]
    if broken and key == 'catalog.js':
        content = content.replace(b'"rosterCount":2029', b'"rosterCount":0')
    route.fulfill(body=content, content_type=mimetypes.guess_type(key)[0])


def no_overflow():
    assert js('document.documentElement.scrollWidth <= innerWidth'), (width, js('document.documentElement.scrollWidth'))


def poster():
    page.wait_for_function('!posterImage.hidden && posterImage.naturalWidth===1080')
    assert js('posterImage.naturalHeight===1440')
    page.click('#posterDialog button[data-fc-click=dismiss]')
    page.wait_for_function('!posterDialog.open && !posterImage.hasAttribute("src")')


with sync_playwright() as pw:
    browser=(pw.webkit if webkit else pw.chromium).launch(executable_path=webkit or shutil.which('chromium'))
    for width, host, broken in [(390,True,False),(320,False,False),(1280,True,False),(375,True,True)]:
        ctx=browser.new_context(viewport={'width':width,'height':844},is_mobile=width<600,has_touch=width<600)
        page=ctx.new_page()
        page.set_default_timeout(5500)
        errors,denied=[],[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('**/*',serve)
        if not webkit:
            ctx.set_offline(True)
        if host:
            # Only injected into this isolated test page. The ZIP does not include host implementations.
            page.add_init_script("""window.signals=[];window.audits=[];
              window.ShaperPerformance={markReady(){
               signals.push([DB.length,localPhotos.size,!!document.querySelector('.view.active'),performance.now()])}};
              window.ColorboxAI={getFullscreenSafeTop:()=>38,security:{checkAudit:async ({content})=>{
                audits.push(content);
                return window.auditResult;
              }}};
            """)
        page.goto(url)
        js=page.evaluate
        assert not errors,errors
        page.wait_for_function('photoCatalogReady && DB.length===2029')
        if broken:
            js("() => new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))")
            assert js('packaged.rosterCount===0 && signals.length===0')
            print('PASS inconsistent catalog suppresses ready',flush=True)
            ctx.close()
            continue
        assert js("typeof isTestMode==='undefined' && !saveBlocked")
        if host:
            page.wait_for_function('signals.length===1')
            assert js('signals[0].slice(0,3)') == [2029,193,True]
            assert js("parseFloat(getComputedStyle(document.querySelector('header')).paddingTop)===38")
            print(width,'first ready (ms)',js('signals[0][3]'),flush=True)
            js("window.dispatchEvent(new Event('shaper:performance:reset'))")
            page.wait_for_function('signals.length===2')
        no_overflow()
        if width==390:
            decoded = js("""async () => {
             const paths=[...new Set([...localPhotos.values()].flatMap(p=>
               [p.portrait,p.action,...Object.values(p.actionByCard||{})].filter(Boolean)
               .map(t=>'images/players/'+t.file)))];
             for(let i=0;i<paths.length;i+=8)await Promise.all(paths.slice(i,i+8).map(src=>{
               const img=new Image();img.src=src;return img.decode();
             }));
             return paths;
            }""")
            assert set(decoded)==photos
            stats=js("""() => {
              const top=DB.filter(p=>p[3]>=95);
              return [localPhotos.size, DB.filter(p=>photoOptions(p[6],true,p[0]).length).length,
                top.filter(p=>photoOptions(p[6],true,p[0]).some(x=>x.action)).length,top.length];
            }""")
            assert stats==[193,410,117,117],stats
            print('PASS decoded 200 files. Photo catalog players, cards with illustration or photo, premium action cards, premium cards',stats,flush=True)
        for _ in range(3):
            page.click('#guideNext')
        assert '赛前球探报告' in page.inner_text('#matches .scout')
        page.click('[data-op="tactic:2"]')
        page.click('[data-op="live"]')
        page.click('[data-op="pause"]')
        page.click('[data-op="tactic:1"]')
        no_overflow()
        page.click('[data-op="quick"]')
        page.wait_for_selector('.prizeResult')
        assert js('state.owned.length===10 && state.career.played===1')
        no_overflow()
        page.click('[data-op="report"]')
        poster()
        if host:
            assert js('audits.length===0')
        page.click('[data-tab=lineup]')
        no_overflow()
        page.fill('#teamName','晴空队')
        for result,hint in ([({'code':401},'登录'),({'code':500},'暂不可用'),({'code':200,'data':False},'未通过')] if host else [(None,'虎扑内')]):
            js('result=>window.auditResult=result',result)
            page.click('#shareLineup')
            page.wait_for_selector('#posterStatus button')
            assert hint in page.inner_text('#posterStatus')
            assert js('!state.teamName && posterImage.hidden')
            if result is None or result.get('code')==200:
                page.click('#posterStatus button')
                poster()
            else:
                page.click('#posterDialog button[data-fc-click=dismiss]')
        if host:
            page.fill('#teamName','晴空一队')
            js('window.auditResult={code:200,data:true}')
            page.click('#shareLineup')
            poster()
            assert js("state.teamName==='晴空一队' && audits.length===4 && audits[3]==='晴空一队'")
        page.click('#showCredits')
        page.fill('#creditFilter','Jordan')
        assert 'Michael Jordan' in page.inner_text('#creditRows')
        page.click('#credits button')
        page.click('[data-tab=album]')
        page.select_option('[data-filter=rarity]','GOAT')
        page.wait_for_function("document.querySelector('#albumCards .action-photo img')?.naturalWidth>0")
        no_overflow()
        page.click('[data-tab=market]')
        no_overflow()
        page.click('[data-tab=recruit]')
        page.click('[data-fc-click=pull][data-arg=coin]')
        assert js('state.owned.length===11')
        saved=js('[state.coins,state.gems,state.career.played]')
        page.reload()
        js('starterGift()')
        assert js('state.giftClaimed && state.owned.length===11')
        assert saved==js('[state.coins,state.gems,state.career.played]')
        assert js("""() => {
            const copy=JSON.parse(localStorage.nbaFCsave);
            copy.owned[0].data=['untrusted cached label'];
            const restored=restoreData(copy);
            if(restored.owned[0].data || !restored.giftClaimed) return false;
            try { restoreData({...copy,saveMode:'test'}); return false; } catch { return true; }
        }""")
        js("""localStorage.setItem('nbaFCsave',JSON.stringify({saveMode:'normal',coins:1297,gems:89,owned:[]}));
        localStorage.setItem('nbaFCsave_test','unchanged')""")
        page.reload()
        assert js("state.coins===1297 && state.gems===89 && state.guide!=='start' && localStorage.nbaFCsave_test==='unchanged'")
        assert not errors,errors
        assert not denied,denied
        print('PASS',width,'host simulation' if host else 'no SDK','gift, live, tactics, result, posters, names, photos, recruit, legacy save, no outside requests',flush=True)
        ctx.close()
    browser.close()
