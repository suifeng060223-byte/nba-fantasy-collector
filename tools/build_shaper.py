"""Turn the existing V4.7 game into a self-contained static Shaper project."""
import argparse
import csv
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

sys.dont_write_bytecode = True
from build_offline import ROOT, SOURCE, VERSION, catalog

ADAPTER = ROOT / 'tools/shaper'
SIMPLE = {
    'Posters.lineup()':'lineup',
    "document.getElementById('posterDialog').close()":'dismiss',
    "document.getElementById('backup').click()":'backup',
    'toggleExchangeCard(this.value,this.checked)':'exchange',
}
BARE = set('starterGift firstGame recommend claimAll manualMarketRefresh selectAllDuplicates '
           'sellSelectedPlayers clearSellSelection dailyCheckin exchangeSelected clearExchangeSelection '
           'playArena refreshOpponent toggleLite exportSave resetGame closeDetail skipDoorReveal closeReveal '
           'renderArena renderMarketSell'.split())


def replace_range(text, start, end, replacement):
    a = text.index(start)
    b = text.index(end, a+len(start))
    return text[:a]+replacement+text[b:]


def attributes(text):
    """Translate only recognized templates into data. Never evaluate attribute strings."""
    def action(match):
        event, expr = match.groups()
        attrs = []
        if expr.startswith('showPlayerDetail('):
            name = 'card'
            attrs = ["${encodeURIComponent(c.id)}","${c.uid||''}"]
        elif expr in SIMPLE:
            name = SIMPLE[expr]
        else:
            name, args = expr[:-1].split('(', 1)
            if name in BARE and not args:
                pass
            elif name in {'switchTab','renderCollection','buyMarket','claimTask','trainPlayer','sellMarketPlayer'}:
                attrs = [args.strip("'")]
            elif name == 'pull':
                attrs = [args.split(',')[1].strip("'")]
            elif name in {'collectionPage','changeSalePage'}:
                attrs = [args]
            elif name == 'setPlayerViewFilter':
                name = 'filter'
                attrs = ['${key}',args.split(',')[1].strip("'")]
            elif name == 'setLineup':
                attrs = ['${pos}']
            elif name == 'toggleSellSelection':
                name = 'sell'
                attrs = ['${c.uid}']
            else:
                raise ValueError(expr)
        out = f'data-fc-{event}="{name}"'
        return out + ''.join(f' data-{key}="{val}"' for key,val in zip(('arg','field'),attrs))
    return re.sub(r'\bon(click|change)="(.*?\))"(?=[\s>])',action,text)


def pack_catalog(folder, pixel_only):
    players, files = catalog(True,csv.writer(io.StringIO()))
    if pixel_only:
        players, files = [], set()
    files.update((ROOT/'images/pixel').glob('*.png'))
    for src in files:
        target = folder / src.relative_to(ROOT)
        target.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(src,target)
    for p in players:
        for photo in [p.get('portrait'),p.get('action'),*p.get('actionByCard',{}).values()]:
            if not photo:
                continue
            photo["credit"] = photo["credit"].replace("https://www.flickr.com/photos/", "Flickr · ").replace("https://www.youtube.com/", "YouTube · ")
            source = urlsplit(photo['source'])
            lic = urlsplit(photo['license'])
            photo['source'] = 'Wikimedia Commons · '+unquote(source.path.split('/wiki/')[-1])
            photo['license'] = ('原图许可说明见该文件的 Licensing 栏' if lic.fragment=='Licensing'
                                else 'Creative Commons · '+lic.path.strip('/'))
    return dict(players=players, pixelOnly=pixel_only, csv=(ROOT/'data/roster.csv').read_text(),rosterCount=2029)


def core(code):
    code = replace_range(code,'const webSources=', 'const localPhotos=', """function assetURL(path){return path}
""")
    code = replace_range(code,' const nba=local?.nbaId;', ' const games=[local?',""" const head=portrait&&{...portrait,url:'images/players/'+portrait.file};
""")
    code = replace_range(code,' const candidates=preferAction','function portraitHTML(', """ return (preferAction?[...games,head]:[head,...games]).filter(Boolean);
}
""")
    code = re.sub(r' let triedBiography=.*?;', '', code)
    code = replace_range(code,'  if(!photo&&!triedBiography)', '  if(!photo){', """  if(credit){
   credit.hidden=!photo;
   credit.textContent=photo?[photo.context,photo.credit,photo.source,photo.license].filter(Boolean).join(' · '):'';
  }
""")
    code = code.replace(' const license=detail?.querySelector(\'.photo-license\');','')
    code = code.replace("webSources?'暂无照片':'球员缩写'", "'球员缩写'")
    code = replace_range(code,'<a class="photo-source', '<div class="action-row">','<p class="photo-source detail-note" hidden></p>')
    code = replace_range(code,'async function readRoster()', 'async function loadExpandedPlayers()', '')
    code = code.replace('const csv=await readRoster();','const csv=packaged.csv;')
    code = replace_range(code,'  let players=packaged?.players;', '  for(const entry of players)', '  const players=packaged.players;\n')
    code = code.replace('renderAll();loadPhotoCoverage();','renderAll();const rosterReady=loadPhotoCoverage();')
    return attributes(code)


def posters(code):
    code = replace_range(code,'// QR matrix',' const el=id=>','const Posters=(()=>{\n')
    code = code.replace("String(state.teamName||'我的梦幻首发')","info.approvedName||'我的梦幻首发'")
    code = code.replace('text(gameURL,',"text('NBA 梦幻收藏家 · 球迷自制',")
    code = replace_range(code,"  if(el('withQR').checked)", '  return canvas.toDataURL', '')
    code = replace_range(code," el('withQR').onchange", ' dialog.onclose', """ el('teamName').value=String(state.teamName||'').slice(0,18);
""")
    return code.replace('  const art=await Promise.all', (ADAPTER/'names.js.inc').read_text()+'  const art=await Promise.all')


def build(folder,pixel_only):
    folder.mkdir(parents=True,exist_ok=True)
    data=pack_catalog(folder,pixel_only)
    template=SOURCE.replace('<html lang="zh-CN">','<html lang="zh-CN" data-edition="community">')
    template=template.replace('<link rel="icon" type="image/svg+xml" href="features/icon.svg">','')
    template=template.replace('<label><input id="withQR" type="checkbox" checked> 网页版二维码</label>', '')
    template=template.replace('进度、队名和个人评分仅保存在当前浏览器的本地存储。',
                              '存档和个人评分保存在当前浏览器中，不会自动同步。')
    template=template.replace('访问站点和图片时，服务方可能收到常规网络请求。',
                              '名册和图片随包提供。使用自定义队名生成阵容或战报海报时，队名会提交虎扑进行内容安全检测。')
    template=template.replace('访问原始来源链接需要联网。','原图按 Wikimedia Commons 文件名标识，可在该站按文件名查询。')
    template=template.replace('<button id="shareLineup"', '<button class="secondary" id="clearTeamName">清空队名</button><button id="shareLineup"')
    template=template.replace('<div id="lineupNotice"', '<p id="nameStatus" class="muted" role="status">生成阵容或战报海报时，自定义队名需由虎扑检测。留空可离线使用默认队名。</p><div id="lineupNotice"')
    if pixel_only:
        template=replace_range(template,'<p>图片按卡框','</p>', '<p>首批 20 幅原创像素插画，不含球员照片或球队标志。其他卡片暂用姓名缩写。')
    blocks=[]
    def style(m):
        blocks.append((ROOT/m[1]).read_text() if m[1] else m[2])
        return ''
    template=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?v=\d+">|<style[^>]*>(.*?)</style>',style,template,flags=re.S)
    blocks.append('header{padding-top:max(10px,env(safe-area-inset-top),var(--host-top,0px))} #nameStatus{font-size:13px;line-height:1.65}')
    (folder/'style.css').write_text('\n'.join(blocks))
    template=template.replace('</head>', '<link rel="stylesheet" href="./style.css">\n</head>')
    def script(m):
        name=m[1]
        if not name:
            name='core.js'
            code=core(m[2])
        elif name=='features/web-sources.js':
            name='catalog.js'
            code='const packaged='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n'
        elif name=='features/credits.js':
            code=(ADAPTER/'credits.js').read_text()
        else:
            code=(ROOT/name).read_text()
            code=code.replace("// Season-ending year. Recaps: https://www.nba.com/news/history-season-recaps","// Season-ending year. Source: NBA History season recaps.")
            if name=='features/posters.js':
                code=posters(code)
            code=attributes(code)
        file=Path(name).name
        (folder/file).write_text(code)
        return f'<script src="./{file}"></script>'
    template=re.sub(r'<script(?: src="([^"?]+)\?v=\d+")?>(.*?)</script>',script,template,flags=re.S)
    # The kit scans only index.html. Declare the external adapter's actual host bindings
    # as non-executable metadata. The adapter also checks these before use.
    bindings={'teamName':'window.ColorboxAI.security.checkAudit', 'header':'window.ColorboxAI.getFullscreenSafeTop()'}
    host=(ADAPTER/'host.js').read_text()
    assert all(path.removesuffix('()')+'(' in host for path in bindings.values())
    contract='<script type="application/json" id="host-api">'+json.dumps(bindings)+'</script>'
    template=template.replace('</head>',contract+'\n</head>')
    template=attributes(template)
    template=template.replace('</body>', '<script src="./host.js"></script>\n</body>')
    shutil.copyfile(ADAPTER/'host.js',folder/'host.js')
    (folder/'index.html').write_text(template)
    for file in folder.glob('*.js'):
        subprocess.run(['node','--check',str(file)],check=True)
    for file in folder.iterdir():
        if file.suffix not in ['.js','.css','.html']:
            continue
        m=re.search(r'https?://|\bfetch\(|\bon(?:click|change)="|gameModeSelect|nbaFCsave_test|<script>',file.read_text())
        if m:
            raise ValueError((file,m.group(),file.read_text()[m.start()-32:m.end()+52]))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('workspace',type=Path,help='Dedicated extracted Shaper skills workspace')
    parser.add_argument('output',type=Path,help='Destination directory, outside the skills workspace')
    parser.add_argument('--pixel-only',action='store_true')
    args=parser.parse_args()
    workspace=args.workspace.resolve()
    output=args.output.resolve()
    scanner=workspace/'skills/runbook/scripts/scan-skill-usage.mjs'
    if not scanner.is_file() or output.is_relative_to(workspace):
        parser.error('Choose an extracted Shaper workspace and a separate output directory')
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=workspace) as tmp:
        build(Path(tmp),args.pixel_only)
        h5=workspace/'h5'
        if h5.exists():
            backup=Path(tempfile.mkdtemp(prefix='previous-',dir=workspace))
            h5.rename(backup/'h5')
        Path(tmp).rename(h5)
    subprocess.run(['node',str(scanner)],cwd=workspace,check=True)
    edition='Pixel-preview' if args.pixel_only else 'Shaper'
    archive=output/f'FC-{VERSION}-{edition}.zip'
    with ZipFile(archive,'w') as z:
        for f in sorted(h5.rglob('*')):
            if f.is_file():
                z.writestr(ZipInfo(f.relative_to(h5).as_posix()), f.read_bytes(), compress_type=ZIP_DEFLATED)
    print(archive,archive.stat().st_size)
