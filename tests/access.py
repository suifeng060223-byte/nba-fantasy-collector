"""Run with Chromium. Set NBA_TEST_CODE to verify the production digest."""
import hashlib
import os
import re
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path('index.html').read_text()
code = os.environ.get('NBA_TEST_CODE')
if not code:
    code = 'FIXTURE-ONLY'
    digest = hashlib.sha256(code.encode()).hexdigest()
    html = re.sub(r"const ACCESS_HASH='[0-9a-f]{64}'", f"const ACCESS_HASH='{digest}'", html)
url = 'https://game.test/'
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page(viewport={'width': 320, 'height': 720})
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.route('**/*', lambda r: r.fulfill(body=html, content_type='text/html')
               if r.request.url == url else r.abort())
    page.goto(url)
    page.evaluate("""() => {
      localStorage.setItem('nbaFC_gameMode_v34','test');
      localStorage.setItem('nbaFCsave',JSON.stringify({...fresh(),coins:4321}));
      localStorage.setItem('nbaFCsave_test_v34',JSON.stringify({...fresh(),coins:1234}));
    }""")
    page.reload()
    assert page.evaluate("!isTestMode()&&state.coins===4321")
    assert not page.locator('#gameModeSelect').count()
    assert '测试模式' not in page.inner_text('body')
    page.click('#codeButton')
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.fill('#codeInput','invalid')
    page.press('#codeInput','Enter')
    page.wait_for_selector('#codeError:not(:empty)')
    assert page.evaluate("!isTestMode() && !sessionStorage.getItem(SESSION_KEY)")
    page.keyboard.press('Escape')
    page.click('#codeButton')
    assert page.input_value('#codeInput') == ''
    page.fill('#codeInput',' '+code.lower()+' ')
    with page.expect_navigation():
        page.click('#codeSubmit')
    assert page.evaluate('isTestMode()&&state.coins===1234')
    page.reload()
    assert page.inner_text('#codeButton') == '退出测试'
    with page.expect_navigation():
        page.click('#codeButton')
    assert page.evaluate("!isTestMode()&&state.coins===4321&&!sessionStorage.getItem(SESSION_KEY)")
    assert not errors, errors
    print('PASS legacy flag, wrong code, cancel, valid code, refresh, exit, saved balances')
    browser.close()
