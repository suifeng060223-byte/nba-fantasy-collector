"""Build both single-file editions without network access or third-party packages."""
import argparse
import base64
import csv
import hashlib
import html
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PHOTOS = ROOT / 'images/players'
SOURCE = (ROOT / 'index.html').read_text(encoding='utf8')
VERSION = re.search(r'<title>.*? (V[\d.]+)</title>', SOURCE)[1]
MIME = {'.png':'image/png', '.webp':'image/webp', '.jpg':'image/jpeg', '.svg':'image/svg+xml'}


def data_uri(path):
    return 'data:' + MIME[path.suffix] + ';base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def license_label(item):
    # Metadata filter for the review candidate, not a legal determination.
    url = item.get('license', '')
    source = item.get('source', '')
    author = item.get('credit', '').strip()
    if author and source.startswith('https://commons.wikimedia.org/wiki/File:'):
        if re.fullmatch(r'https?://creativecommons\.org/licenses/by(?:-sa)?/[\d.]+/?', url):
            return 'CC BY-SA' if '/by-sa/' in url else 'CC BY'
        if url.startswith('https://creativecommons.org/publicdomain/zero/1.0/'):
            return 'CC0'
        if url == source + '#Licensing' and author.endswith('/ Public domain'):
            return '清单标注公有领域，需复核'
    return ''


def catalog(community, report):
    players, files = [], set()
    for player in json.loads((PHOTOS / 'manifest.json').read_text(encoding='utf8'))['players']:
        entry = {'name': player['name']}
        items = [(kind,'',player[kind]) for kind in ('portrait','action') if kind in player]
        if 'nbaId' in player:
            number = player['nbaId']
            items.append(('nbaId','',{'file':f'{number}.webp','credit':'NBA.com',
                                      'source':f'https://cdn.nba.com/headshots/nba/latest/260x190/{number}.png'}))
        items.extend(('actionByCard',key,item) for key,item in player.get('actionByCard',{}).items())
        for kind,card,item in items:
            path = (PHOTOS / item['file']).resolve()
            if not path.is_relative_to(PHOTOS) or not path.is_file():
                raise ValueError(path)
            label = license_label(item)
            if community:
                report.writerow([player['name'],card,kind,item['file'],'保留' if label else '排除',
                                 label or '缺少适用许可记录',item['credit'],item['source'],item.get('license','')])
                if not label:
                    continue
            files.add(path)
            if card:
                entry.setdefault('actionByCard',{})[card] = item
            else:
                entry[kind] = player[kind]
        if len(entry)>1:
            players.append(entry)
    if not community:
        assert files == {p for p in PHOTOS.rglob('*') if p.suffix in ('.webp','.jpg')}
    return players, files


def embed(page, players, files):
    data = {'players':players, 'csv':(ROOT / 'data/roster.csv').read_text(encoding='utf8')}
    encoded = json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    blocks = ['<script type="application/json" id="offlineCatalog">'+encoded+'</script>']
    for path in sorted(files):
        name = html.escape(path.relative_to(ROOT).as_posix(),quote=True)
        blocks.append('<script type="application/octet-stream" id="asset/'+name+'">'+data_uri(path)+'</script>')
    def script(match):
        name = match[1]
        if name=='features/web-sources.js':
            return '\n'.join(blocks)
        code = (ROOT / name).read_text(encoding='utf8')
        assert '</script' not in code.lower()
        return '<script>\n'+code+'\n</script>'
    def style(match):
        return '<style>\n'+(ROOT / match[1]).read_text(encoding='utf8')+'\n</style>'
    page = re.sub(r'<link rel="stylesheet" href="([^"?]+)\?v=\d+">',style,page)
    page = page.replace('href="features/icon.svg"','href="'+data_uri(ROOT / 'features/icon.svg')+'"')
    page = re.sub(r'<script src="([^"?]+)\?v=\d+"></script>',script,page)
    assert 'id="offlineCatalog"' in page and '<script src=' not in page and 'rel="stylesheet"' not in page
    assert 'nbaFCsave_test' not in page and 'gameModeSelect' not in page
    return page.encode('utf8')


def build(out, community, report):
    players, files = catalog(community, report)
    edition = 'community' if community else 'offline'
    page = SOURCE.replace('<html lang="zh-CN">',f'<html lang="zh-CN" data-edition="{edition}">')
    page = page.replace('访问站点和图片时，服务方可能收到常规网络请求。','图片与球员资料均内置，无需联网。主动打开来源链接时可能产生网络请求。')
    page = page.replace('type="checkbox" checked> 网页版二维码','type="checkbox"> 网页版二维码')
    print(edition,'players:',len(players),'photos:',len(files),
          'actions:',sum(('action' in p)+len(p.get('actionByCard',{})) for p in players))
    if not community:
        files.update((ROOT / 'matches/logos').glob('*.svg'))
    files.update((ROOT / 'images/pixel').glob('*.png'))
    content = embed(page,players,files)
    if community:
        target = out / f'FC-{VERSION}-Hupu-candidate.zip'
        with ZipFile(target,'w') as archive:
            archive.writestr(ZipInfo('index.html'),content,compress_type=ZIP_DEFLATED,compresslevel=7)
        with ZipFile(target) as archive:
            assert archive.namelist()==['index.html'] and archive.read('index.html')==content
    else:
        target = out / f'FC-{VERSION}-offline.html'
        target.write_bytes(content)
    print(target.name,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    out=parser.parse_args().directory.resolve()
    out.mkdir(parents=True,exist_ok=True)
    with (out / 'photo-review.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        report=csv.writer(stream)
        report.writerow(['球员','指定卡','用途','文件','候选包','依据','署名','图源','许可记录'])
        for community in [False,True]:
            build(out,community,report)
