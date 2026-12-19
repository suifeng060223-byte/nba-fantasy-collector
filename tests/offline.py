"""Validate the packaged files on disk. Usage: python tests/offline.py OUTPUT_DIR"""
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

out = Path(sys.argv[1]).resolve()
webkit = os.environ.get('WEBKIT_BIN')
with TemporaryDirectory() as directory, sync_playwright() as pw:
    with ZipFile(next(out.glob('FC-*-Hupu-candidate.zip'))) as archive:
        assert archive.namelist() == ['index.html']
        candidate = Path(archive.extract('index.html',directory))
    browser=(pw.webkit if webkit else pw.chromium).launch(executable_path=webkit or shutil.which('chromium'))
    for path,photo_count in [(next(out.glob('FC-*-offline.html')),1002),(candidate,200)]:
        ctx=browser.new_context(viewport={'width':375,'height':812},is_mobile=True,has_touch=True)
        page=ctx.new_page()
        errors=[]
        unexpected=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        # Deliver only the initial document from disk. No file: navigation is required.
        url='https://offline.test/'
        page.route('**/*',lambda r:r.fulfill(path=path,content_type='text/html; charset=utf-8') if r.request.url==url else r.abort())
        page.on('request',lambda r:unexpected.append(r.url[:130]) if r.url!=url and not r.url.startswith(('data:','blob:')) else None)
        page.set_default_timeout(15000)
        # WebKit blocks even the mocked document in offline mode. The route above rejects all other URLs.
        if not webkit:ctx.set_offline(True)
        page.goto(url,wait_until='domcontentloaded',timeout=45000)
        js=page.evaluate
        assert not errors, errors
        page.wait_for_function('photoCatalogReady&&DB.length===2029')
        assert js("!webSources&&typeof isTestMode==='undefined'&&!saveBlocked")
        stats=js("""async () => {
          const nodes=[...document.querySelectorAll('script[id^="asset/"]')];
          for(let i=0;i<nodes.length;i+=10){
            await Promise.all(nodes.slice(i,i+10).map(n=>{
              const img=new Image();
              img.src=assetURL(n.id.slice(6));
              return img.decode();
            }));
          }
          const top=DB.filter(p=>p[3]>=95);
          const actions=top.filter(p=>photoOptions(p[6],true,p[0]).some(x=>x.action));
          const count=DB.filter(p=>photoOptions(p[6],true,p[0]).length).length;
          return [nodes.filter(n=>n.id.startsWith('asset/images/players/')).length,nodes.length,
                  localPhotos.size,count,actions.length,top.length];
        }""")
        print(path.name,'photos, all assets, players, cards, premium coverage:',stats,flush=True)
        assert stats[0]==photo_count and stats[4]==stats[5] and stats[5]>0
        if path==candidate: assert stats[0]+20==stats[1]
        else: assert stats[1]==1030
        page.click('#guideNext')
        page.click('#guideNext')
        page.click('#guideNext')
        assert '赛前球探报告' in page.inner_text('#matches .scout')
        page.click('[data-op="tactic:2"]')
        page.click('[data-op="quick"]')
        page.wait_for_selector('.prizeResult')
        assert js('state.owned.length===10&&state.career.played===1')
        assert js('document.documentElement.scrollWidth<=innerWidth')
        page.click('[data-op="report"]')
        page.wait_for_function('posterImage.naturalWidth===1080')
        page.click('#posterDialog button')
        page.click('#showCredits')
        page.fill('#creditFilter','Jordan')
        assert 'Michael Jordan' in page.inner_text('#creditRows')
        page.click('#credits button')
        page.reload(wait_until='domcontentloaded',timeout=45000)
        assert js('state.career.played===1&&state.giftClaimed&&state.owned.length===10')
        js("""() => {showPlayerDetail(encodeURIComponent('Michael Jordan'))}""")
        page.wait_for_function("document.querySelector('#detail .action-photo img')?.naturalWidth>0")
        assert not errors,errors
        assert not unexpected,unexpected
        print('PASS offline gift, first match, poster, credits, reload, premium photo. No extra requests.',flush=True)
        ctx.close()
    browser.close()
