"""Run from the repo root with Python Playwright and Chromium. Optional CSV via NBA_CSV."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path.cwd()
csv = os.getenv('NBA_CSV')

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
        if(entry.action)files.push(entry.action.file);
      }
      for(let i=0;i<files.length;i+=20){
        await Promise.all(files.slice(i,i+20).map(file=>{
          const img=new Image();
          img.src='images/players/'+file;
          return img.decode();
        }));
      }
      const stats={files:files.length};
      for(const rarity of ['all','殿堂','GOAT']){
        const rows=DB.slice(0,500).filter(p=>rarity==='all'||rarityByOVR(p[3])===rarity);
        const keys=[...new Set(rows.map(p=>photoKey(p[6])))];
        stats[rarity]=[rows.length,rows.filter(p=>localPhotos.get(photoKey(p[6]))?.action).length,
          keys.length,keys.filter(k=>localPhotos.has(k)).length,keys.filter(k=>localPhotos.get(k)?.action).length];
      }
      return stats;
    }""")
    print(result)
    assert result['all'][2:4] == [93,93]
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
