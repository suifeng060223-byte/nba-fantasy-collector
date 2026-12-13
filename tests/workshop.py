"""From repo root run python tests/workshop.py. WEBKIT_BIN selects WebKit."""
from pathlib import Path
from time import monotonic
import os, shutil, threading, json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
    webkit=os.environ.get('WEBKIT_BIN')
    browser=(pw.webkit if webkit else pw.chromium).launch(executable_path=webkit or shutil.which('chromium'))
    for width in ([390] if webkit else [360,1280]):
        page=browser.new_page(viewport={'width':width,'height':840},is_mobile=width<500,has_touch=width<500)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)) or print('page error',e,flush=True))
        page.on('dialog',lambda d:d.accept())
        page.set_default_timeout(12500)
        js=page.evaluate
        def fits():
            assert js('document.documentElement.scrollWidth<=innerWidth'),(width,js('document.documentElement.scrollWidth'))
        def click(selector):
            page.locator(selector).first.click()
        def ready():
            page.wait_for_function("DB.length>=2000&&localPhotos.size>=951")
        start=monotonic()
        page.goto(url)
        ready()
        assert js('!isTestMode()&&!state.giftClaimed')
        fits()
        click('#guideNext')
        assert js('state.owned.length===10&&state.pulls===0&&state.owned.some(c=>getOVR(c)>=90)')
        js('starterGift()')
        assert js('state.owned.length===10')
        page.wait_for_function("document.querySelector('#tipoff img')?.naturalWidth>0")
        fits()
        click('#guideNext')
        assert js("lineupMetrics().chosen.length===5&&Matches.check(state.lineup,-1).errors.length===0")
        click('#guideNext')
        click('[data-op=quick]')
        page.wait_for_selector('.prizeResult')
        print(width,'first game seconds',round(monotonic()-start,2),flush=True)
        fits()
        assert js('state.matches.daily.count===1')
        page.reload()
        ready()
        js('starterGift()')
        assert js('state.owned.length===10&&state.matches.daily.count===1&&!document.querySelector("#guideNext")')
        js("switchTab('lineup')")
        fits()
        assert js("""() => {
          const c=state.owned.find(c=>!lineupUidSet().has(String(c.uid)));
          state.matches.squads[1]={PG:c.uid};
          sellMarketPlayer(c.uid);
          return state.owned.length===10&&lineupUidSet().has(String(c.uid));
        }""")
        with page.expect_download() as download:click('footer button[onclick="exportSave()"]')
        data=json.loads(download.value.path().read_text())
        assert data['saveMode']=='normal' and data['giftClaimed']
        def upload(d):
            page.set_input_files('#backup',{'name':'save.json','mimeType':'application/json','buffer':json.dumps(d).encode()})
        upload(dict(data,saveMode='test',coins=1))
        page.wait_for_timeout(100)
        assert js('state.coins>1')
        data.pop('saveMode')
        data['coins']=3141
        with page.expect_navigation():upload(data)
        ready()
        assert js('state.coins===3141&&state.owned.length===10')
        js("sessionStorage.setItem(SESSION_KEY,ACCESS_HASH)")
        page.reload()
        ready()
        js("starterGift()")
        assert js('isTestMode()&&!state.owned.length&&!document.querySelector("#guideNext")')
        js("sessionStorage.removeItem(SESSION_KEY)")
        page.reload()
        ready()
        assert js("!isTestMode()&&state.coins===3141")
        js("""() => {
          state.owned=DB.slice(0,650).map((p,i)=>({uid:1000+i,id:p[0]}));
          switchTab('collection');
        }""")
        assert page.locator('#collectionGrid .card').count()==36
        fits()
        assert not errors,errors
        page.close()
    browser.close()
server.shutdown()
