"""Render all Hall versions from the packaged offline game."""
from pathlib import Path
import sys
import shutil
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1])
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    page=b.new_page(viewport={'width':1360,'height':900})
    page.route('**/*',lambda r:r.fulfill(body=(root/'FC-V4.8-Pixel.html').read_bytes(),content_type='text/html; charset=utf-8') if r.request.url=='https://game.test/' else r.abort())
    page.goto('https://game.test/',timeout=180000)
    page.evaluate("""async start => {
      const cards=start ? seasonCards.slice(start).map(c=>({...c,ovr:player(c.cardId)[3]})) : rarityPool('殿堂').map(p=>({...Versions.lookup(p.cardId),ovr:p[3]}))
        .sort((a,b)=>a.name.localeCompare(b.name)||a.year-b.year);
      if((!start&&cards.length!==83)||cards.some(c=>!c.imageId))throw Error('Missing Hall artwork');
      const sheet=document.createElement('main');
      sheet.innerHTML=`<header><strong>${start?"新增赛季卡":"殿堂收藏"}</strong>　 ${cards.length} 张　 ·　 V4.8</header>
      <section>${cards.map(c=>`<article>
      <img src="${assetURL(Versions.art(c.cardId).url)}">
      <b>${c.name}</b><div>${c.season} · ${c.team}</div><small>${c.ovr}　${c.trait}</small>
      </article>`).join('')}</section>`;
      document.body.replaceChildren(sheet);
      document.head.querySelectorAll('style').forEach(s=>s.remove());
      await Promise.all([...sheet.querySelectorAll('img')].map(img=>img.decode()));
    }""",int(sys.argv[2]) if len(sys.argv)>2 else 0)
    page.add_style_tag(content="""
    body{background:#060f20;color:#d7eaff;font:16px Arial,sans-serif;margin:32px}
    header{font-size:22px;margin:10px 0 24px;color:#86cfff}strong{font-size:36px;color:white}
    section{display:grid;grid-template-columns:repeat(6,1fr);gap:14px}
    section:has(> article:nth-child(50):last-child){grid-template-columns:repeat(5,1fr)}
    section:has(> article:nth-child(103):last-child){grid-template-columns:repeat(7,1fr)}
    section:has(> article:nth-child(103):last-child) img{width:160px}
    article{text-align:center;background:#102442;border:1px solid #7ba8d4;border-radius:12px;padding:10px 0}
    img{display:block;width:180px;margin:0 auto 10px;border-radius:6px;image-rendering:pixelated}
    b{font-size:15px;color:white;display:block;line-height:19px;min-height:38px}
    div{font-size:14px;margin-bottom:6px}small{color:#ffc86c}
    """)
    page.screenshot(full_page=True,path=root/("new.png" if len(sys.argv)>2 else "hall-83.png"))
    b.close()
