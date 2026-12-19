"""Audit the entire runtime catalog including base cards and immutable legacy keys."""
import csv
import shutil
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(sys.argv[1])
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    page=browser.new_page()
    page.route("**/*",lambda route:route.fulfill(body=(root/"FC-V4.8-Pixel.html").read_bytes(),content_type="text/html; charset=utf-8") if route.request.url=="https://game.test/" else route.abort())
    page.add_init_script("window.ShaperPerformance={markReady(){window.ready=true}}")
    page.goto("https://game.test/", timeout=180000)
    page.wait_for_function("window.ready")
    rows=page.evaluate("""DB.map(p=>{
      const v=seasonCards.find(x=>x.cardId===p.cardId);
      const art=photoOptions(p[6],true,p.cardId)[0];
      if(Boolean(v)!==Boolean(art?.pixel)||v&&art.url!=='images/pixel/'+v.imageId+'.png')throw Error(p.cardId);
      return [p.cardId,p.playerId,p[6],rarityByOVR(p[3]),p[3],p[1],p[7],v?.source||'待核对',v?.imageId||'缺图']
    }).sort((a,b)=>b[4]-a[4])""")
    browser.close()
assert len(rows)==len({r[0] for r in rows})
with (root/"coverage.csv").open("w",encoding="utf-8-sig",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["内部存档键","球员ID","姓名","品质","基础评分","游戏球队","显示版本","赛季统计来源","独立插画ID"])
    writer.writerows(rows)
print(len(rows),sum(r[-1]=="缺图" for r in rows))
