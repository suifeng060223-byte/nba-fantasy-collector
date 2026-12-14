"""Check the Shaper ZIP and the single-file companion, using only packaged resources."""
import sys
import os
import shutil
import hashlib
import mimetypes
import re
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

root=Path(sys.argv[1]).resolve()
with ZipFile(next(root.glob('*-Pixel-preview.zip'))) as z:
    assert not z.testzip()
    files={k:z.read(k) for k in z.namelist()}
art={f for f in files if f.startswith('images/')}
assert len(art)==52 and all(re.fullmatch(r'images/pixel/[a-z0-9-]+\.png',f) for f in art)
assert len({hashlib.sha256(files[k]).digest() for k in art})==52
assert all(re.fullmatch(r'[a-z]+\.(js|html|css)',k) for k in files.keys()-art)
url='https://game.test/demo/'
webkit=os.environ.get('WEBKIT_BIN')
def serve(r):
    key=r.request.url.removeprefix(url) or 'index.html'
    if key not in source:
        denied.append(key[:100])
        r.abort()
    else:r.fulfill(body=source[key],content_type=mimetypes.guess_type(key)[0])

with sync_playwright() as pw:
    b=(pw.webkit if webkit else pw.chromium).launch(executable_path=webkit or shutil.which('chromium'))
    for width in [390,320,1280]:
        source=files if width!=320 else {'index.html':(root/'FC-V4.8-Pixel.html').read_bytes()}
        ctx=b.new_context(viewport={'width':width,'height':855},is_mobile=width<600)
        p=ctx.new_page()
        errors,denied=[],[]
        p.set_default_timeout(4500)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.route('**/*',serve)
        if not webkit:ctx.set_offline(True)
        p.add_init_script('window.ShaperPerformance={markReady(){window.ready=true}}')
        p.goto(url)
        js=p.evaluate
        assert not errors,errors
        p.wait_for_function('window.ready')
        totals=js("""() => [DB.length,new Set(DB.map(x=>x.cardId)).size,new Set(DB.map(x=>x.playerId)).size,
          DB.filter(x=>x.imageId).length,new Set(seasonCards.map(v=>v.playerId)).size,
          DB.filter(p=>/^赛季待核/.test(p[7])).length]""")
        print(width,totals,flush=True)
        print(js('Object.fromEntries(["GOAT","殿堂"].map(r=>[r,[rarityPool(r).filter(p=>p.imageId).length,rarityPool(r).length]]))'))
        assert totals[:2]==[2029,2029] and totals[3:5]==[52,25]
        assert js("""seasonCards.every(v=>{
         const p=player(v.cardId);return p.imageId===v.imageId&&athleteKey(p)===v.playerId&&p[1]===v.team&&
          eligiblePositions(p).join()===v.positions.join()&&matchEditions[v.cardId][1]===v.age
         }) && DB.every(p=>!(/2K[0-9]/.test(cardLabel(p[0])+p[7])))""")
        assert js("""seasonCards.every((v,i)=>{
          const peer=seasonCards[i^1];
          return v.playerId===peer.playerId && Object.keys(v.attributes).some(k=>v.attributes[k]>peer.attributes[k])
        })""")
        p.click('#openSeasons')
        for i in range(0,52,2):
            p.locator('[data-year-pair="'+str(i)+'"]').evaluate('b=>b.click()')
            p.wait_for_function("""[...document.querySelectorAll('.yearCards img')].filter(x=>x.naturalWidth===160&&x.naturalHeight===174).length===2""")
            assert js('document.documentElement.scrollWidth<=innerWidth')
            assert js("""i=>[...document.querySelectorAll('.yearCards img')].every((img,j)=>img.dataset.file.includes(seasonCards[i+j].imageId))""",i)
        p.locator('[data-year-pair="0"]').evaluate('b=>b.click()')
        p.wait_for_function("document.querySelector('.yearCards img')?.naturalWidth>0")
        if width==390 and not webkit:
            p.locator('#yearPair').screenshot(path=root/'compare-mobile.png')
        p.locator('.yearCards .card').first.click()
        assert '28.4 分' in p.inner_text('.yearData')
        assert p.locator('#detail .detail-stat').count()==8
        assert js('document.documentElement.scrollWidth<=innerWidth')
        p.click('[data-fc-click="closeDetail"]')
        # A legacy backup with no playerId, cardId or imageId fields.
        js("""() => {
            localStorage.nbaFCsave=JSON.stringify({...fresh(),coins:4421,giftClaimed:true,
             owned:seasonCards.map((v,i)=>({id:v.cardId,uid:i+1,level:0})),
             lineup:{PG:9,SG:4,SF:1,PF:12,C:8},album:{[seasonCards[0].cardId]:97}})
        }""")
        p.reload()
        assert js("""state.coins===4421 && state.owned.length===52 && state.owned.every(c=>c.id===c.cardId)
         && lineupMetrics().chosen.length===5 && Object.keys(state.album).length===52 &&
         restoreData(JSON.parse(localStorage.nbaFCsave)).owned.length===52""")
        assert js("""() => {
          const prev=state.lineup;
          state.lineup={PG:2,SF:1};cleanLineup();
          const ok=lineupMetrics().chosen.length===1 && state.owned.length===52;
          state.lineup=prev;save();return ok;
        }""")
        p.click('[data-tab=matches]')
        p.click('[data-op=history]')
        p.click('[data-op="go:0"]')
        p.click('[data-op="tactic:3"]')
        p.click('[data-op=quick]')
        p.wait_for_selector('.prizeResult')
        assert js('state.career.played===1')
        assert not re.search('2K[0-9]',p.inner_text('#matches'))
        assert any(x in p.inner_text('.commentary') for x in ['开路先锋','弱侧协防','关键后仰'])
        assert p.locator('.reviews .review img[data-file^="images/pixel/"]').count()>=5
        p.click('[data-op=report]')
        p.wait_for_function("posterImage.naturalWidth===1080")
        coins=js('state.coins')
        p.reload()
        assert js('state.career.played===1 && state.owned.length===52') and js('state.coins')==coins
        assert not errors and not denied,(errors,denied)
        ctx.close()
        print('PASS comparison, details, save, duplicate, tactics, report, no external loads',flush=True)
    b.close()
