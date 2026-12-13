"""Run from repository root with Playwright and Chromium."""
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.route('**/*', lambda route: route.fulfill(path=Path('index.html'))
               if route.request.url == 'http://game.test/' else route.abort())
    page.goto('http://game.test/')
    page.evaluate("""() => {
      window.drawTest=(...scores)=>showReveal(scores.map((score,i)=>({
        id:DB.find(p=>p[3]===score)[0],uid:i+1,rarity:rarityByOVR(score)
      })));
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
    page.wait_for_selector('#doorStage',state='hidden')
    assert page.locator('#revealCards .card').count()==1
    page.evaluate('closeReveal(); drawTest(95,97)')
    assert page.locator('#doorStage.goat').count()==0
    page.evaluate('skipDoorReveal()')
    assert '97' in page.inner_text('.reveal-stats')
    assert not errors,errors
    browser.close()
