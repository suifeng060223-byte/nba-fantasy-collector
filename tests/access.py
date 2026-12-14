"""Production-only progression, cost checks and legacy data isolation."""
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright


def serve(route):
    url = urlsplit(route.request.url)
    path = Path(url.path.lstrip('/') or 'index.html')
    if url.hostname == 'game.test' and path.is_file():
        return route.fulfill(path=path)
    route.abort()


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_context(viewport={'width': 320, 'height': 720}).new_page()
    page.set_default_timeout(6000)
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.context.route('**/*', serve)
    page.goto('https://game.test/')
    js = page.evaluate
    js("""() => {
      sessionStorage.setItem('nbaFC_mode_v46','test');
      localStorage.setItem('nbaFC_gameMode_v34','test');
      localStorage.setItem('nbaFCsave',JSON.stringify({...fresh(),coins:4321,unlimitedGems:false}));
      localStorage.setItem('nbaFCsave_test_v34',JSON.stringify({...fresh(),coins:1234,unlimitedGems:true}));
    }""")
    page.reload()
    assert js("state.coins===4321&&state.gems===120&&!('unlimitedGems' in state)")
    assert not page.locator('#gameModeSelect,#codeButton,#modeNotice,#codeDialog').count()
    assert '测试模式' not in page.inner_text('body')
    assert js("typeof switchGameMode==='undefined' && typeof isTestMode==='undefined'")
    assert js("document.documentElement.scrollWidth<=innerWidth")
    assert js('''() => {
      const backup=JSON.parse(localStorage.nbaFCsave);
      for(const flags of [{saveMode:'test'},{unlimitedGems:true},{saveMode:'normal',unlimitedGems:true}]){
        try{restoreData({...backup,...flags});return false}catch{}
      }
      return restoreData({...backup,unlimitedGems:false}).coins===4321;
    }''')
    assert js('''() => {
       const orig=Math.random,buckets={};
       for(let i=0;i<10000;i++){
         Math.random=()=>(i+.5)/10000;
         const r=rarityRoll();
         buckets[r]=(buckets[r]||0)+1;
       }
       Math.random=orig;return buckets;
    }''')=={'普通':5500,'稀有':2500,'史诗':1500,'传奇':300,'殿堂':180,'GOAT':20}
    assert js('''() => {
      const old=localStorage.nbaFCsave;
      const noOp=()=>{};
      window.alert=noOp;window.confirm=()=>true;window.showReveal=noOp;
      pull(1,'coin');pull(1,'gem');pull(10,'ten');
      if(state.coins!==4221||state.gems!==20||state.pulls!==12)return false;
      const market=state.market;
      manualMarketRefresh();pull(10,'ten');
      if(state.market!==market||state.gems!==20||state.pulls!==12)return false;
      state.gems=50;manualMarketRefresh();
      if(state.market===market||state.gems!==0)return false;
      const m=state.market[0];
      state.coins=m.price;buyMarket(m.slot);
      if(state.coins!==0||state.owned.length!==13)return false;
      pull(1,'coin');pull(1,'gem');buyMarket(state.market[0].slot);
      if(state.owned.length!==13||state.coins!==0||state.gems!==0)return false;
      const c=state.owned.find(x=>getOVR(x)<99);
      trainPlayer(c.uid);
      if(c.level)return false;
      state.coins=250;trainPlayer(c.uid);
      if(c.level!==1||state.coins!==0)return false;
      localStorage.nbaFCsave=old;
      return true;
    }''')
    page.reload()
    assert js("state.coins===4321&&!state.career")
    js("starterGift();recommend();switchTab('arena')")
    assert js('lineupMetrics().chosen.length===5')
    assert js("document.documentElement.scrollWidth<=innerWidth")
    js("""() => {
      state.opponentName=ARENA_TEAMS[0];
      state.opponentPower=lineupMetrics().total+15;
      Math.random=()=>.61;
      renderArena();
    }""")
    page.select_option('#arenaTactic','2')
    assert '对位有利' in page.inner_text('#arenaHint')
    assert js('arenaEdge()===7')
    page.click('#arenaButton')
    assert js("state.career.upsets===1&&state.arenaWins===1&&state.career.played===1")
    assert '以弱胜强' in page.inner_text('#arenaResult')
    assert js("state.coins===4321+400+150+150+300&&state.gems===133")
    js("switchTab('club')")
    assert page.locator('#careerBoard progress').count()==4
    page.reload()
    assert js('state.career.played===1&&state.coins===5321')
    assert js('!JSON.parse(localStorage.nbaFCsave_test_v34).career')
    js('''() => {
       state.achievements.pull30=true;
       state.pulls=120;
       save();switchTab('club');
    }''')
    assert '领取 2 档' in page.inner_text('[data-club-goal=pull]')
    page.click('[data-club-goal=pull]')
    assert js('state.coins===6471&&state.gems===144&&state.achievements.pull60&&state.achievements.pull100')
    page.reload()
    js("switchTab('club')")
    assert page.is_disabled('[data-club-goal=pull]')
    assert js('state.clubBest.cards===10&&state.coins===6471')
    assert js('document.documentElement.scrollWidth<=innerWidth')
    assert js('''() => {
      const backup=JSON.parse(localStorage.getItem(SAVE_KEY));
      if(restoreData(backup).career.upsets!==1)return false;
      backup.career.wins=-1;
      try{restoreData(backup);return false}catch(e){return true}
    }''')
    assert not errors, errors
    js("localStorage.nbaFCsave=localStorage.nbaFCsave_test_v34")
    page.reload()
    assert js('saveBlocked&&state.coins===1200&&!persist()&&localStorage.nbaFCsave===localStorage.nbaFCsave_test_v34')
    js("localStorage.removeItem('nbaFCsave')")
    page.reload()
    assert js("state.coins===1200&&state.guide==='start'&&!saveBlocked")
    assert not errors, errors
    print('PASS retired mode, legacy saves, 10000 probability intervals, wallet checks, arena and career')
    browser.close()
