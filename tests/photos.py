"""Run from the repo root with Python Playwright and Chromium. Optional CSV via NBA_CSV."""
import hashlib
import json
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path.cwd()
csv = os.getenv('NBA_CSV')
library = root / 'images' / 'players'
players = json.loads((library / 'manifest.json').read_text(encoding='utf-8'))['players']
files = []
for entry in players:
    assert bool(entry.get('nbaId')) != bool(entry.get('portrait')), entry
    if 'nbaId' in entry:
        files.append(library / f"{entry['nbaId']}.webp")
    for kind in ('portrait', 'action'):
        if kind in entry:
            photo = entry[kind]
            assert photo['source'].startswith('https://')
            if kind == 'portrait':
                assert photo['credit'].strip()
            files.append(library / photo['file'])
    for photo in entry.get('actionByCard', {}).values():
        assert photo['source'].startswith('https://') and photo['credit'].strip()
        files.append(library / photo['file'])
assert set(files) == {f for f in library.rglob('*') if f.suffix in ('.webp', '.jpg')}
assert len(files) == len({hashlib.sha256(f.read_bytes()).digest() for f in files})

def serve(route):
    url = route.request.url
    if url.startswith('http://game.test/'):
        path = root / url.removeprefix('http://game.test/')
        if path.is_file():
            return route.fulfill(path=path)
    if csv and url.endswith('nba_players.csv'):
        return route.fulfill(path=csv, headers={'Access-Control-Allow-Origin': '*'})
    route.abort()

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.route('**/*', serve)
    page.goto('http://game.test/index.html')
    page.wait_for_function("document.getElementById('playerDatabaseCount').textContent.includes('本地照片覆盖')",timeout=5000)
    print(page.inner_text('#playerDatabaseCount'))
    result = page.evaluate("""async () => {
      const files=[];
      for(const entry of localPhotos.values()){
        if(entry.nbaId)files.push(entry.nbaId+'.webp');
        if(entry.portrait)files.push(entry.portrait.file);
        if(entry.action)files.push(entry.action.file);
        for(const photo of Object.values(entry.actionByCard||{}))files.push(photo.file);
      }
      for(let i=0;i<files.length;i+=20){
        await Promise.all(files.slice(i,i+20).map(file=>{
          const img=new Image();
          img.src='images/players/'+file;
          return img.decode();
        }));
      }
      const keys=new Set(DB.map(p=>photoKey(p[6]||p[0])));
      const hasPortrait=p=>!!(p?.nbaId||p?.portrait);
      const stats={files:files.length,players:localPhotos.size,
        unique:keys.size,portraits:[...keys].filter(k=>hasPortrait(localPhotos.get(k))).length,
        coveredCards:DB.filter(p=>hasPortrait(localPhotos.get(photoKey(p[6]||p[0])))).length};
      for(const rarity of ['all','殿堂','GOAT']){
        const rows=DB.slice(0,500).filter(p=>rarity==='all'||rarityByOVR(p[3])===rarity);
        const keys=[...new Set(rows.map(p=>photoKey(p[6])))];
        stats[rarity]=[rows.length,rows.filter(p=>localPhotos.get(photoKey(p[6]))?.action).length,
          keys.length,keys.filter(k=>localPhotos.has(k)).length,keys.filter(k=>localPhotos.get(k)?.action).length];
      }
      return stats;
    }""")
    print(result)
    assert result['files'] == len(files)
    assert result['players'] == len(players)
    assert result['all'][2:4] == [93,93]
    assert result['portraits'] == (len(players) if csv else 93)
    goat = page.evaluate("""async () => {
      const grid=document.createElement('div');
      document.body.append(grid);
      const rows=rarityPool('GOAT');
      grid.innerHTML=rows.map(p=>cardHTML({id:p[0],rarity:'GOAT'})).join('');
      await new Promise(resolve=>requestAnimationFrame(resolve));
      const cards=[...grid.querySelectorAll('.rarity-GOAT')];
      const loaded=await Promise.all(cards.map(async (card,i)=>{
        const img=card.querySelector('.action-photo img');
        await img.decode();
        if(!img.naturalWidth || card.querySelector('.photo-caption').textContent!=='比赛实拍')
          throw new Error(rows[i][0]);
        return [rows[i][0],img.getAttribute('src')];
      }));
      grid.remove();
      return Object.fromEntries(loaded);
    }""")
    assert len(goat) == result['GOAT'][0] == 34
    assert all(url.startswith('images/players/action-') for url in goat.values())
    assert goat['Magic Johnson · 2K11'].endswith('/action-77142.jpg')
    assert goat['Magic Johnson · 2K15'].endswith('/action-77142-2k15.jpg')
    assert goat['Hakeem Olajuwon · 2K21'].endswith('/action-165.jpg')
    page.evaluate("showPlayerDetail(encodeURIComponent('Magic Johnson · 2K15'))")
    page.wait_for_selector('#detail .photo-license')
    assert 'Steve Lipofsky' in page.inner_text('#detail .photo-source')
    if csv:
        page.evaluate("showPlayerDetail(encodeURIComponent('Mark Aguirre'))")
        page.wait_for_function("document.querySelector('#detail img')?.naturalWidth>0")
        assert page.locator('#detail img').get_attribute('src').endswith('/markaguirre.webp')
        assert 'Keith Allison' in page.inner_text('#detail .photo-source')
        assert page.locator('#detail .photo-license').get_attribute('href').startswith('https://creativecommons.org/')
    assert page.evaluate("""() => {
      const normal=photoOptions('Jason Kidd',false), premium=photoOptions('Jason Kidd',true);
      return normal[0].url.endsWith('/jasonkidd.webp') && premium[0].action &&
        premium[1].url===normal[0].url && photoOptions('Vitor Luiz Faverani',false)[0].url.endsWith('/vitorluizfaverani.webp');
    }""")
    for mode,key in [('normal','nbaFCsave'),('test','nbaFCsave_test_v34')]:
        page.evaluate("""([mode,key])=>{
          localStorage.setItem(GAME_MODE_KEY,mode);
          localStorage.setItem(key, JSON.stringify({...fresh(),coins:4321, pulls:87,
            owned:[{id:'Michael Jordan',uid:123,level:2,locked:true,rarity:'GOAT'}],lineup:{SG:123}}));
        }""",[mode,key])
        page.reload()
        page.wait_for_selector('#recent .action-photo img')
        assert page.evaluate("state.coins===4321 && state.pulls===87 && state.owned[0].locked && state.owned[0].level===2 && state.lineup.SG==123")
        assert page.evaluate("document.querySelector('#recent img').src.endsWith('action-893.jpg')")
    page.route('**/action-893.jpg',lambda route:route.abort())
    page.reload()
    page.wait_for_function("document.querySelector('#recent img')?.src.endsWith('/893.webp') && document.querySelector('#recent img').naturalWidth>0")
    assert page.inner_text('#recent .photo-caption')=='球员照片'
    page.route("**/manifest.json",lambda route:route.abort())
    page.reload()
    page.wait_for_function("document.querySelector('#recent .photo-missing') && document.getElementById('playerDatabaseCount').textContent.includes('清单不可用')")
    assert page.evaluate("state.owned[0].id==='Michael Jordan'")
    assert not errors, errors
    browser.close()
