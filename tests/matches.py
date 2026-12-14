"""Run from the repository root with Python Playwright and Chromium."""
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
    page = browser.new_page(viewport={'width': 375, 'height': 812})
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route('**/*', serve)
    page.goto('http://game.test/')
    js = page.evaluate

    def click(op):
        page.locator(f'#matches [data-op="{op}"]').click()

    def fits():
        assert js('document.documentElement.scrollWidth <= innerWidth')
        assert js("""[...document.querySelectorAll('#matches button,#matches select')]
            .every(e=>e.getBoundingClientRect().right<=innerWidth)""")

    def reload():
        page.reload()
        js("switchTab('matches')")

    def fixed_win(margin, assists):
        js("""([margin,ast])=>{window.playPossession=g=>{
          g.teams[0].points=100+margin;g.teams[1].points=100;
          g.mvp=g.teams[0].players[0];g.mvp.ast=ast;g.done=true;
        }}""", [margin, assists])
        click('quick')

    assert not errors, errors
    js("""() => {
      const ids=['Stephen Curry','Michael Jordan','LeBron James','Tim Duncan','Nikola Jokic'];
      const old={coins:2400,gems:65,pulls:32,owned:ids.map((id,i)=>({id,uid:i+1,level:0,locked:true})),
       lineup:{PG:1,SG:2,SF:3,PF:4,C:5}};
      localStorage.setItem(saveKey(),JSON.stringify(old));
    }""")
    reload()
    assert js("new Set(Array.from({length:11},(_,i)=>weekIds(weekNumberAtRotation+i)).flat()).size===11")
    assert js('state.pulls===32&&state.owned[1].locked&&state.lineup.PF===4&&classicTeams.length===12')
    assert page.locator('#matches article.locked').count() == 11
    assert js("document.querySelector('[data-tab=matches]').getBoundingClientRect().right<=innerWidth")
    assert js("weekNumber(Date.UTC(2026,11,14))===weekNumber(Date.UTC(2026,11,13,23,59,59))+1")
    assert js("""[starsFor(0,30),starsFor(9,20),starsFor(10,19),starsFor(10,20)]""") == [0,1,2,3]
    assert js("""() => {
      const original=Math.random;
      let seed=12345;
      Math.random=()=>((seed=seed*16807%2147483647)/2147483647);
      for(let i=0;i<100;i++){
        const g=newGame(classicSide(classicTeams[i%12],86),classicSide(classicTeams[0],86));
        g.teams[0].tactic=i%5;
        while(!g.done && g.log.length<600)playPossession(g);
        if(!g.mvp||g.period<4||g.teams[0].points===g.teams[1].points)return false;
        for(const team of g.teams){
          if(team.players.reduce((n,p)=>n+p.pts,0)!==team.points||
             team.players.some(p=>p.pts!==p.fg*2+p.trey||p.fg>p.fga||p.trey>p.tpa||p.energy>=100))return false;
        }
      }
      const g=newGame(classicSide(classicTeams[0],86),classicSide(classicTeams[1],86));
      g.period=4;g.time=1;Math.random=()=>.01;playPossession(g);Math.random=original;
      return g.period===5&&g.time===300&&!g.done;
    }""")
    fits()
    click('go:0')
    fits()
    assert '麦克海尔' in page.inner_text('.scout')
    assert '外线三分' in page.inner_text('.scout')
    click('tactic:4')
    assert '对位不利' in page.inner_text('#playHint')
    click('tactic:0')
    assert js('Matches.check(state.lineup,-1).errors') == []
    click('live')
    page.wait_for_function("document.querySelector('.commentary div')")
    click('pause')
    click('tactic:2')
    assert '对位有利' in page.inner_text('#playHint')
    fits()
    click('quick')
    assert '战术克制改变投篮结果' in page.inner_text('.tacticRecap')
    assert '全场最佳' in page.inner_text('#matches')
    fits()
    page.set_viewport_size({'width':1280,'height':850})
    fits()
    js("""() => {
      state.coins=2400;state.gems=65;delete state.matches;delete state.career;save();
    }""")
    coins,gems=2400,65
    # Base + daily entries, incremental stars, career tiers and daily assist goal.
    rounds=[(1,10,1,830,7),(10,19,2,680,5),(10,20,3,1180,11),
            (20,23,3,80,0),(1,10,3,1030,11)]
    for margin,ast,expected,c,d in rounds:
        coins+=c
        gems+=d
        reload()
        click('go:0')
        fixed_win(margin,ast)
        assert js('[state.coins,state.gems,state.matches.stars[0]]') == [coins,gems,expected]
    reload()
    assert js('state.career')==dict(played=5,wins=5,assists=82,upsets=0)
    assert js('state.matches.skills.claimed')==['pass']
    assert js('[state.coins,state.gems]')==[coins,gems]
    assert page.locator('#matches article.locked').count()==10
    assert js("""() => {
      const v=state.lineup;
      if(!Matches.check({...v,PG:5},-1).errors.some(s=>s.includes('不能担任')))return false;
      const other=DB.find(p=>p[6]==='Stephen Curry'&&p[0]!=='Stephen Curry');
      state.owned.push({uid:6,id:other[0]});
      if(!Matches.check({...v,SG:6},-1).errors.some(s=>s.includes('同一球员')))return false;
      if(![0,1,2,3,4,6,7].every(i=>Matches.check(v,i).errors.length))return false;
      if(Matches.check(v,5).errors.length)return false;
      const unknown=DB.find(x=>!matchEditions[x[0]]&&x[2]==='PG');
      state.owned.push({uid:7,id:unknown[0]});
      return Matches.check({...v,PG:7},7).errors.some(s=>s.includes('缺少'))&&
       new Set(Array.from({length:8},(_,i)=>weekIds(i)).flat()).size===8;
    }""")
    page.set_viewport_size({'width':320,'height':740})
    for attempt in range(2):
        reload()
        js('window.weekNumber=()=>1001')
        click('weekly')
        fits()
        assert page.locator('#matches article').count()==3
        click('go:5')
        fits()
        if not attempt:
            page.select_option('#matches [data-slot="PG"]','')
            assert page.locator('[data-op="quick"]').is_disabled()
            assert js('state.lineup.PG===1')
            click('back')
            click('go:4')
            assert js('state.matches.squads[4].PG===1')
            click('back')
            click('go:5')
            assert page.input_value('#matches [data-slot="PG"]')==''
            page.select_option('#matches [data-slot="PG"]','1')
        fixed_win(10,20)
        coins+=80+(750 if attempt==0 else 0)
        gems+=8 if attempt==0 else 0
        assert js('[state.coins,state.gems,state.matches.wins[5]]')==[coins,gems,1001]
    click('back')
    js('window.weekNumber=()=>1004')
    click('weekly')
    click('go:5')
    assert page.input_value('#matches [data-slot="PG"]')=='1'
    fixed_win(1,0)
    coins+=830
    gems+=8
    assert js('[state.coins,state.gems,state.matches.wins[5]]')==[coins,gems,1004]
    js("""() => {
      sessionStorage.setItem(SESSION_KEY,'test');
      localStorage.setItem('nbaFCsave_test_v34',JSON.stringify({...fresh(),owned:state.owned,lineup:state.lineup}))
    }""")
    reload()
    assert js('isTestMode()&&state.matches.stars.length===0&&!state.matches.wins[5]')
    click('go:0')
    fixed_win(10,20)
    assert js('state.coins===2780&&state.gems===135&&state.career.played===1')
    js("sessionStorage.removeItem(SESSION_KEY)")
    reload()
    assert js('[state.coins,state.gems,state.matches.stars[0],state.pulls,state.career.played]')==[coins,gems,3,32,8]
    # Recreate pre-bonus history and a week one win short of the chest.
    js("""() => {
      state.matches.stars=[3,3,3,2];
      delete state.matches.bonuses;
      state.matches.wins={4:1004,6:1004};
      save();
    }""")
    for attempt in range(2):
        reload()
        js('window.weekNumber=()=>1004')
        click('weekly')
        click('go:5')
        fixed_win(1,0)
        fits()
        coins+=980 if attempt else 1630
        gems+=10 if attempt else 20
        assert js('[state.coins,state.gems,state.matches.sweep]')==[coins,gems,1004]
        assert ('本周全胜宝箱' in page.inner_text('.prizeResult')) == (attempt==0)
    reload()
    click('go:3')
    fixed_win(10,20)
    coins+=2330
    gems+=27
    assert js('[state.coins,state.gems]')==[coins,gems]
    assert '第 1 章 6 星' in page.inner_text('.prizeResult')
    assert '第 1 章通关' in page.inner_text('.prizeResult')
    assert '第 1 章 12 星' in page.inner_text('.prizeResult')
    fits()
    click('go:4')
    js("state.matches.daily.day='2000-01-01'")
    fixed_win(-4,10)
    assert '今日出赛 1/3' in page.inner_text('.prizeResult')
    coins+=530 # 150 assists reached even on a loss
    gems+=4
    assert js('[state.coins,state.gems]')==[coins,gems]
    for n,delta in [(2,180),(3,180),(3,30)]:
        coins+=delta
        reload()
        click('go:4')
        fixed_win(-4,10)
        assert js('[state.coins,state.gems,state.matches.daily.count]')==[coins,gems,n]
    assert not errors, errors
    # Win with a favourable majority and ten threes. Replays only pay base coins.
    for i in range(3):
        reload()
        click('go:0')
        if i==2:
            js("state.matches.skills.day='2000-01-01'")
        js('''() => { window.playPossession=g=>{
          const t=g.teams[0];t.points=30;g.mvp=t.players[0];g.mvp.trey=10;
          t.favorable=51;t.attackCount=100;g.done=true;
        }}''')
        click('quick')
        coins+=80+(350 if i!=1 else 0)
        gems+=5 if i!=1 else 0
        assert js('[state.coins,state.gems]')==[coins,gems]
    reload()
    assert js('state.career.played===18&&state.career.wins===14')
    assert js('state.matches.skills.claimed')==['three','coach']
    assert not errors, errors
    print('Reward checks passed')
    print('PASS: 100 games, OT, tactics, rules, saves, rewards, mode isolation, 320/375/1280 layouts')
    browser.close()
