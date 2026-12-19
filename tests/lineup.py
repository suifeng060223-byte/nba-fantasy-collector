"""Run from repository root with Playwright and Chromium."""
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

csv = '''index,Player,From,To,Pos,Ht,Wt,Birth Date,Colleges
0,Alaa Abdelnaby,1991,1995,F-C,6-10,240,"June 24, 1968",Duke
1,Luka Dončić,2019,2022,G-F,6-7,230,"February 28, 1999",
2,Anfernee Hardaway,1994,2008,G-F,6-7,195,"July 18, 1971",Memphis
'''


def serve(route):
    url = route.request.url
    if url == 'http://game.test/':
        return route.fulfill(path=Path('index.html'))
    path=Path(url.removeprefix('http://game.test/').split('?')[0])
    if path.as_posix() in ('data/seasons.js','features/versions.js','matches/data.js','features/chemistry.js'):
        return route.fulfill(path=path)
    if url.endswith('data/roster.csv'):
        return route.fulfill(body=csv, headers={'Access-Control-Allow-Origin': '*'})
    route.abort()


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page(viewport={'width':390, 'height':844})
    page.set_default_timeout(6000)
    errors = []
    messages = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('dialog', lambda dialog: (messages.append(dialog.message), dialog.accept()))
    page.route('**/*', serve)
    page.goto('http://game.test/')
    page.wait_for_function('DB.length===532')
    print(page.evaluate("""() => ({
        base: new Set(DB.slice(0,500).filter(p=>eligiblePositions(p).length>1).map(athleteKey)).size,
        wilt: positionLabel(player('Wilt Chamberlain')),
        historical:positionLabel(player('Alaa Abdelnaby'))
    })"""))
    assert page.evaluate("""() => DB.every(p=>eligiblePositions(p)[0]===p[2])
        && athleteKey(player('Luka Dončić'))===athleteKey(player('Luka Doncic'))
        && athleteKey(player('Penny Hardaway'))===athleteKey(player('Anfernee Hardaway'))
        && eligiblePositions(player('Wilt Chamberlain')).join()==='C,PF'
        && !eligiblePositions(player('Yao Ming')).includes('PG')""")
    for old_flag in [False,True]:
        page.evaluate("""oldFlag=>{
          const ids=['Wilt Chamberlain · 2K18','Wilt Chamberlain · 2K26','Wilt Chamberlain · 2K26',
                     'Stephen Curry','Michael Jordan','LeBron James','Luka Dončić','Luka Doncic','Alaa Abdelnaby'];
          const owned=ids.map((id,i)=>({id,uid:i+1,locked:i===0}));
          sessionStorage.setItem('nbaFC_mode_v46',oldFlag?'test':'');
          localStorage.setItem('nbaFCsave',
            JSON.stringify({...fresh(),coins:321,owned,lineup:{C:1,PF:'2',PG:4,SG:5,SF:6}}));
        }""",old_flag)
        page.reload()
        page.wait_for_function('DB.length===532')
        page.evaluate("switchTab('lineup')")
        assert page.evaluate("""!state.lineup.C && state.lineup.PF==='2' && state.coins===321 &&
          state.owned.length===9 && state.owned[0].locked && lineupMetrics().chosen.length===4""")
        assert page.locator('[aria-label="C位置球员"] option').filter(has_text='Wilt').count()==0
        assert page.locator('[aria-label="PF位置球员"] option').filter(has_text='Wilt').count()==3
        page.evaluate("setLineup('C','3'); setLineup('C','1'); setLineup('PG','1')")
        assert len(messages)==3, messages
        messages.clear()
        assert page.evaluate("!state.lineup.C && state.lineup.PG===4")
        page.select_option('[aria-label="PF位置球员"]','1')
        page.select_option('[aria-label="PF位置球员"]','')
        page.select_option('[aria-label="C位置球员"]','2')
        page.evaluate("setLineup('PF','9')")
        assert page.evaluate("lineupMetrics().chosen.length===5")
        page.reload()
        page.wait_for_function('DB.length===532')
        assert page.evaluate("state.lineup.PF==='9' && state.lineup.C==='2'")
        page.evaluate("setLineup('PG','8'); setLineup('SG','7')")
        assert len(messages)==1 and '已在 PG' in messages[0]
        messages.clear()
        page.evaluate("state.lineup.PF=1")
        assert page.evaluate("lineupMetrics().chosen.length===4")
    assert not errors, errors
    browser.close()
