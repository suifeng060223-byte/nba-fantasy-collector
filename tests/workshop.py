"""From repo root run python tests/workshop.py. WEBKIT_BIN selects WebKit."""
from pathlib import Path
from time import monotonic
import os, shutil, threading, json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def copyfile(self,source,outputfile):
        try:super().copyfile(source,outputfile)
        except (BrokenPipeError,ConnectionResetError):pass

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
            page.wait_for_function("DB.length>=2028&&localPhotos.size>=951")
        def poster(button,kind):
            click(button)
            page.wait_for_function("!posterImage.hidden&&posterImage.naturalWidth===1080&&posterImage.naturalHeight===1440")
            fits()
            if not webkit and width==360:
                with page.expect_download() as dl:click('#savePNG')
                dl.value.save_as('/tmp/'+kind+'.png')
            click('#posterDialog button')
        start=monotonic()
        page.goto(url)
        ready()
        assert js('!state.giftClaimed&&state.coins===1200')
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
        page.wait_for_function("document.querySelector('.scoreboard').getBoundingClientRect().top >= document.querySelector('header').getBoundingClientRect().bottom - 1")
        print(width,'first game seconds',round(monotonic()-start,2),flush=True)
        fits()
        assert js('state.matches.daily.count===1')
        poster('[data-op=report]','report')
        assert page.locator('.review').count()==10
        assert page.locator('.review select').first.select_option('9')==['9']
        assert js("state.matches.ballot[0][1]===9")
        assert js("""() => {
          if(pairings.length!==12||DB.some(p=>!POS.includes(p[2])||p[3]<60||p[3]>99))return false;
          for(const g of pairings){
            const cards=g.players.map(([name])=>({data:player(name+' · '+seasonLabel(g.year)),id:name+' · '+seasonLabel(g.year)}));
            if(links(cards).active.length!==1||links(cards.slice(1)).active.length)return false;
          }
          const cold=gradePerformance({pts:2,fga:12,fg:1,stl:0,blk:0,to:0,reb:1,ast:0},false);
          return cold.note.includes('冰凉')&&cold.grade<5;
        }""")
        page.reload()
        ready()
        js('starterGift()')
        assert js('state.owned.length===10&&state.matches.ballot[0][1]===9&&state.matches.daily.count===1&&!document.querySelector("#guideNext")')
        js("switchTab('lineup')")
        page.fill('#teamName','洛城追梦队')
        poster('#shareLineup','lineup')
        js("showPlayerDetail(encodeURIComponent(state.owned[0].id),state.owned[0].uid)")
        poster('#shareCard','card')
        click('#cardLock')
        assert js('state.owned[0].locked')
        js("closeDetail()")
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
        js("sessionStorage.setItem('nbaFC_mode_v46','test')")
        page.reload()
        ready()
        js("starterGift()")
        assert js("state.coins===3141&&state.owned.length===10&&state.giftClaimed")
        upload(dict(data,unlimitedGems=True,coins=1))
        page.wait_for_timeout(150)
        assert js("state.coins===3141&&state.owned.length===10")
        js("""() => {
          state.owned=DB.slice(0,650).map((p,i)=>({uid:1000+i,id:p[0]}));
          switchTab('collection');
        }""")
        assert page.locator('#collectionGrid .card').count()==36
        js("switchTab('market')")
        assert page.locator('#marketSellGrid .card').count()==30
        js("changeSalePage(1)")
        assert js('salePage===1')
        fits()
        js("""() => {
          state.owned=DB.filter(p=>p[1]==='湖人').map((p,i)=>({id:p[0],uid:i+10001}));
          save();state.owned=[];save();switchTab('album');
        }""")
        assert page.locator('[data-filter=club] option').count()==31
        assert js("state.album['Kobe Bryant']===98")
        assert js("""() => {
          const coins=state.coins;
          Album.claim(0);Album.claim(0);
          return state.coins===coins+500;
        }""")
        page.select_option('[data-filter=draft]','1996')
        page.select_option('[data-filter=have]','已获得')
        assert page.locator('#albumCards .card').count()>0
        fits()
        js("toggleLite()")
        assert js("document.documentElement.classList.contains('lite')")
        assert js("""() => {
          state.owned=DB.map((p,i)=>({uid:i+1,id:p[0]}));
          const cards=ownedPlayers();
          const era=c=>matchEditions[c.id]?.[0];
          const filters=[
           c=>c.rarity==='普通',c=>c.data[1]==='湖人',c=>getOVR(c)<=84,c=>c.rarity!=='GOAT',
           c=>getOVR(c)<85,null,c=>era(c)<2000,c=>matchEditions[c.id]?.[1]<=23,
           c=>c.data[1]==='勇士',c=>era(c)>=1990&&era(c)<=1999,
           c=>Album.facts(c.data).country&&Album.facts(c.data).country!=='USA'
          ];
          for(let rule=0;rule<filters.length;rule++){
           const slots=rule===5?Object.fromEntries(['Stephen Curry','Michael Jordan','LeBron James','Tim Duncan','Nikola Jokic'].map((id,j)=>[POS[j],cards.find(c=>c.id===id).uid])):bestFive(cards.filter(filters[rule]));
           if(!slots||Matches.check(slots,rule).errors.length)throw new Error('ineligible rule '+rule);
          }
          const weak=bestFive(cards.filter(c=>c.data[1]==='NBA历史'&&!Album.facts(c.data).country));
          return [8,9,10].every(i=>Matches.check(weak,i).errors.length>0);
        }""")
        assert not errors,errors
        page.close()
    browser.close()
server.shutdown()
