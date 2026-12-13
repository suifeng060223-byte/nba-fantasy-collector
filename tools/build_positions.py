"""Run from repo root: python tools/build_positions.py 'Player Totals.csv' nba_players.csv

Season positions: https://www.kaggle.com/datasets/sumitrodatta/nba-aba-baa-stats
Expansion roster: https://github.com/ricky1435/NBA-Reference-Scraper
Embed a compact table so position eligibility also works offline.
"""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


def key(name):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', name.lower()))


page = Path('index.html')
html = page.read_text()
cards = json.loads('[' + html.split('const DB=[')[1].split('];')[0] + ']')
games = defaultdict(Counter)
names = defaultdict(set)
debut = {}
with open(sys.argv[1], encoding='utf-8-sig') as seasons:
    for row in csv.DictReader(seasons):
        year = int(row['season'])
        if year > 2026 or not int(row['g'] or 0):
            continue
        pid = row['player_id']
        names[key(row['player'])].add(pid)
        debut[pid] = min(year, debut.get(pid, year))
        if row['pos'] in ('PG', 'SG', 'SF', 'PF', 'C') and not row['team'].endswith('TM'):
            games[pid][row['pos']] += int(row['g'])

groups = defaultdict(list)
seen = {p[0].lower() for p in cards}
base = {key(p[6]) for p in cards}
for name in sorted(base):
    ids = names[name]
    pid = {'patrickewing':'ewingpa01', 'pennyhardaway':'hardaan01'}.get(name)
    if not pid:
        assert len(ids) == 1, name
        pid = next(iter(ids))
    groups[' '.join(pos for pos, _ in games[pid].most_common())].append(name)

with open(sys.argv[2], encoding='utf-8-sig') as roster:
    for row in csv.DictReader(roster):
        if len(seen) >= 2000:
            break
        name = row['Player'].rstrip('*').strip()
        if not name or name.lower() in seen:
            continue
        seen.add(name.lower())
        ids = [pid for pid in names[key(name)] if debut[pid] == int(row['From'])]
        if len(ids) == 1 and games[ids[0]]:
            positions = ' '.join(pos for pos, _ in games[ids[0]].most_common())
            groups[positions].append(key(name) + ':' + row['From'])

start = '// BEGIN SEASON POSITIONS'
end = '// END SEASON POSITIONS'
lines = [start, 'const careerPositions=new Map();', 'for(const [roles,players] of Object.entries({']
for positions, keys in sorted(groups.items()):
    lines.append(f" '{positions}': '{' '.join(sorted(keys))}',")
lines.extend(["})){", " const positions=roles.split(' ');",
              " for(const k of players.split(' '))careerPositions.set(k,positions);", "}", end])
page.write_text(html[:html.index(start)] + '\n'.join(lines) + html[html.index(end)+len(end):])
print(len(base), sum(map(len, groups.values()))-len(base), len(seen))
