"""Check mode selection, per-tab state and independent legacy saves."""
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
      localStorage.setItem('nbaFC_gameMode_v34','test');
      localStorage.setItem('nbaFCsave',JSON.stringify({...fresh(),coins:4321}));
      localStorage.setItem('nbaFCsave_test_v34',JSON.stringify({...fresh(),coins:1234}));
    }""")
    page.reload()
    assert js("!isTestMode()&&state.coins===4321")
    assert page.input_value('#gameModeSelect') == 'normal'
    assert not page.locator('#codeButton,#codeDialog').count()
    assert js("document.documentElement.scrollWidth<=innerWidth")
    with page.expect_navigation():
        page.select_option('#gameModeSelect','test')
    assert js('isTestMode()&&state.coins===1234')
    page.reload()
    assert page.input_value('#gameModeSelect') == 'test'
    assert '测试模式' in page.inner_text('#modeNotice')
    other = page.context.new_page()
    other.goto('https://game.test/')
    assert other.evaluate("!isTestMode()&&state.coins===4321")
    other.close()
    js("starterGift()")
    assert not js('state.giftClaimed')
    with page.expect_navigation():
        page.select_option('#gameModeSelect','normal')
    assert js("!isTestMode()&&state.coins===4321&&!state.career")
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
      const backup=JSON.parse(localStorage.getItem(saveKey()));
      if(restoreData(backup).career.upsets!==1)return false;
      backup.career.wins=-1;
      try{restoreData(backup);return false}catch(e){return true}
    }''')
    assert not errors, errors
    print('PASS direct selection, tab isolation, legacy balances, 320px arena upset and career')
    browser.close()
