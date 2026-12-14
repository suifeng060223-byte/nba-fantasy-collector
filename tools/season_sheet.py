"""Render the pilot selection and game estimates from the actual delivered sprites."""
from pathlib import Path
import sys
import shutil
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1])
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    page=b.new_page(viewport={'width':1360,'height':900})
    page.route('**/*',lambda r:r.fulfill(body=(root/'FC-V4.8-Pixel.html').read_bytes(),content_type='text/html; charset=utf-8') if r.request.url=='https://game.test/' else r.abort())
    page.goto('https://game.test/')
    page.evaluate("""() => {
      const pairs=[];
      for(let i=0;i<seasonCards.length;i+=2){
        const vs=seasonCards.slice(i,i+2);
        const strip=vs.map(v=>`<article>
          <img src="${assetURL(Versions.art(v.cardId).url)}">
          <section>${v.season}　${v.team} #${v.number}</section>
          <aside>${v.trait}　·　${v.positions.join('/')}</aside>
          </article>`).join('');
        const ratings=['终结','投射','组织','防守','力量','速度'].map((k,j)=>{
          const [a,b]=vs.map(v=>Object.values(v.attributes)[j]);
          return `<div><span style="color:${a>b?'#ffc863':'#b4c9e6'}">${a}</span>${k}<span style="color:${b>a?'#ffc863':'#b4c9e6'}">${b}</span></div>`;
        }).join('');
        pairs.push(`<figure><h2><small>${String(i/2+1).padStart(2,"0")}</small>${vs[0].name}</h2>
           <div class="two">${strip}</div><div class="six">${ratings}</div></figure>`);
      }
      const box=document.createElement('main');
      box.id='sheet';
      box.innerHTML=`<div id="eyeline">FANTASY COLLECTOR　 /　 SEASONS　　 +　　 VOL. 01　　 /　　 V4.8</div>
       <h1>同一球星，两种打法 <span>像素赛季　01 — ${seasonCards.length}</span></h1>
       <div id="figures">${pairs.join('')}</div>
       <div id="foot">首批原创像素插画　·　每组数字对应左右两版，较高值以金色标出。属性为游戏估值，非官方评分。</div>`;
      document.body.replaceChildren(box);
      document.head.querySelectorAll('style').forEach(s=>s.remove());
    }""")
    page.add_style_tag(content="""
    *{box-sizing:border-box;margin:0}body{font-family:Arial,sans-serif;background:#071020;color:#f6f8fe}
    main{padding:40px 48px}
    #eyeline{color:#75dfdc;letter-spacing:3px;font-size:15px;font-weight:bold}
    h1{font-size:48px;display:flex;justify-content:space-between;align-items:center;margin:14px 0 28px}
    h1 span{color:#ffc863;font-size:21px}
    #figures,.two,.six{display:grid;grid-template-columns:1fr 1fr;gap:22px}
    figure{border:1px solid #2d4563;background:#101e36;border-radius:18px;padding:20px 24px}
    h2{font-size:29px;margin-bottom:16px;letter-spacing:0.2px}
    small{font-size:17px;color:#7ae7df;margin-right:16px}
    .two{gap:14px}
    img{width:100%;display:block;image-rendering:pixelated;border-radius:9px}
    section{font-size:20px;margin-top:14px;font-weight:bold}
    aside{color:#83e2df;font-size:17px;margin:5px 0 16px}
    .six{border-top:1px solid #29405c;grid-template-columns:repeat(3,1fr);gap:8px 20px;padding-top:15px}
    .six div{display:flex;justify-content:space-between;color:#a6bfd9;align-items:center;font-size:16px}
    .six span{font:bold 19px monospace}
    #foot{color:#a6bfd9;font-size:18px;margin-top:26px}
    """)
    page.evaluate("async()=>Promise.all([...document.images].map(img=>img.decode()))")
    page.screenshot(full_page=True,path=root/'36-seasons.png')
    b.close()
