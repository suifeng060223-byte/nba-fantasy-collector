"""Pack the Shaper pixel pilot as a local, double-clickable companion file."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys
import base64
import json
import re
import csv

out=Path(sys.argv[1])
with ZipFile(next(out.glob('FC-*-Pixel-preview.zip'))) as z:
    files={k:z.read(k) for k in z.namelist()}
html=files['index.html'].decode().replace('<link rel="stylesheet" href="./style.css">','<style>'+files['style.css'].decode()+'</style>')
images={k:'data:image/png;base64,'+base64.b64encode(v).decode() for k,v in files.items() if k.startswith('images/pixel/')}
def inline(m):
    code=files[m[1]].decode()
    if m[1]=='core.js':
        code=code.replace('function assetURL(path){return path}', 'const pixelBytes='+json.dumps(images)+';function assetURL(path){return pixelBytes[path]}')
    assert '</script' not in code.lower()
    return '<script>'+code+'</script>'
html=re.sub('<script src="[.]/([a-z]+[.]js)"></script>',inline,html)
(out/'FC-V4.8-Pixel.html').write_text(html)
cards=json.loads(files['seasons.js'].decode().split('=',1)[1].strip()[:-1])
assert set(images)=={"images/pixel/"+v["imageId"]+".png" for v in cards} and len(images)==len(cards)
with (out/'seasons.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow('球员,赛季,球队,年龄,球衣,位置,特性,终结,投射,组织,防守,力量,速度,篮板,三分,场次,场均分,板,助,断,帽,失误,荣誉,playerId,cardId（内部旧档键）,imageId,来源,状态'.split(','))
    for v in cards:
        writer.writerow([v[k] for k in ('name','season','team','age','number')]+['/'.join(v['positions']),v['trait'],*v['attributes'].values(),v['games'],*v['perGame'].values(),' / '.join(v['honors'])]+[v[k] for k in ('playerId','cardId','imageId','source','verification')])
with ZipFile(out/'FC-V4.8-Pixel-art.zip','w',ZIP_DEFLATED) as z:
    for k in images:z.writestr(k,files[k])
    z.write(out/'seasons.csv','seasons.csv')
    z.write('data/README.md','sources.txt')
