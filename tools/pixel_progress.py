"""Compare a browser coverage export to the frozen full V4.7 roster, not file counts."""
from collections import Counter
import csv
from pathlib import Path
import sys

root = Path(sys.argv[1])
baseline = Path(__file__).resolve().parents[1] / 'data/pixel-target.csv'
with baseline.open(encoding='utf-8-sig') as stream:
    targets = {row['cardId']: row['playerId'] for row in csv.DictReader(stream)}
assert len(targets)==1389 and len(set(targets.values()))==954
with (root/'coverage.csv').open(encoding='utf-8-sig') as stream:
    reader=csv.reader(stream)
    header=next(reader)
    cards={r[0]:r for r in reader}
assert len(cards)==2029
assert all(cards[k][1]==pid for k,pid in targets.items())
todo=[cards[k] for k in targets if cards[k][-1]=='缺图']
done=[cards[k] for k in targets if cards[k][-1]!='缺图']
assert len(done)==len({r[-1] for r in done})
seen={r[1] for r in done}
todo.sort(key=lambda r:(-int(r[4]),r[1] in seen,r[1],r[0]))
with (root/'remaining.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    w=csv.writer(stream)
    w.writerow(header[:7]+['该球员已有插画'])
    for r in todo:
        w.writerow(r[:7]+['有' if r[1] in seen else '无'])
print('V4.7 target:',len(done),'of',len(targets),'cards,',len(seen),'of 954 players')
print('Remaining:',len(todo),Counter(r[3] for r in todo))
