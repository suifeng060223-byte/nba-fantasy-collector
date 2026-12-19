"""Run from repository root with Playwright and Chromium."""
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    def serve(route):
        path=route.request.url.removeprefix('http://game.test/').split('?')[0] or 'index.html'
        if path in ('index.html','data/seasons.js','features/versions.js','matches/data.js','features/chemistry.js'):
            return route.fulfill(path=Path(path))
        route.abort()
    page.route('**/*', serve)
    page.goto('http://game.test/')
    page.evaluate("""() => {
      window.drawTest=(...scores)=>showReveal(scores.map((score,i)=>({
        id:DB.find(p=>p[3]===score)[0],uid:i+1,rarity:rarityByOVR(score)
      })));
    }""")
    assert page.evaluate("""() => {
      const host=document.createElement('div');
      document.body.append(host);
      const teams=new Set(DB.map(p=>p[1]));
      const colors=new Set();
      for(const team of teams){
        host.innerHTML=cardHTML({data:['Test',team,'PG',99,'GOAT'],id:'Test',rarity:'GOAT'});
        const card=host.firstElementChild;
        const style=getComputedStyle(card);
        if(card.dataset.goat!==team || style.backgroundColor==='rgba(0, 0, 0, 0)')return false;
        if(!style.backgroundImage.includes('conic-gradient'))return false;
        colors.add(style.backgroundColor+style.getPropertyValue('--gem'));
      }
      host.remove();
      return teams.size===30 && colors.size===30;
    }""")
    for width,height in [(390,844),(1280,800),(844,390)]:
        page.set_viewport_size(dict(width=width,height=height))
        page.evaluate('drawTest(90,95,98,92,97,91,99,96,93,94)')
        box=page.locator('#doorStep').bounding_box()
        print(width,box,flush=True)
        assert abs(box['x']+box['width']/2-width/2)<2
        assert abs(box['y']+box['height']/2-height/2)<2
        assert page.locator('#doorStage.goat.show').count()==1
        page.evaluate('skipDoorReveal()')
        assert '99' in page.inner_text('.reveal-stats')
        page.evaluate('closeReveal()')
    page.evaluate('drawTest(98)')
    page.wait_for_selector('#doorPlayer .rarity-GOAT')
    assert page.locator('#doorStep').is_hidden()
    assert page.evaluate("doorStage.dataset.goat===doorPlayer.firstElementChild.dataset.goat && getComputedStyle(doorStage).getPropertyValue('--club')==='#552583'")
    page.wait_for_selector('#doorStage',state='hidden')
    assert page.locator('#revealCards .card').count()==1
    page.evaluate('closeReveal(); drawTest(95,97)')
    assert page.locator('#doorStage.goat').count()==0
    page.evaluate('skipDoorReveal()')
    assert '97' in page.inner_text('.reveal-stats')
    page.set_viewport_size(dict(width=390,height=844))
    for score,tier,particles in [(90,'传奇',16),(95,'殿堂',0),(99,'GOAT',36)]:
        page.evaluate(f'closeReveal(); drawTest({score})')
        assert page.get_attribute('#doorStage','data-tier')==tier
        assert page.locator('.door-sparks i').count()==particles
        page.wait_for_selector('#doorFrame.open')
        assert page.locator('#doorPlayer .card').count()==0
        page.evaluate('skipDoorReveal()')
        assert page.locator('#revealCards .card').count()==1
    for score in [79,82,87]:
        page.evaluate(f'closeReveal(); drawTest({score})')
        assert page.locator('#doorStage').is_hidden()
        assert page.locator('#revealCards .card').count()==1
    assert not errors,errors
    browser.close()
