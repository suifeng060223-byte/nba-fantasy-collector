"""Build the fixed 20-card pilot. Pass an NBA ABA BAA Stats archive as argument."""
import csv
import io
import json
import sys
from zipfile import ZipFile

# player, end year, team, uniform, legacy suffix (* = chemistry), attributes, activation, title
# Finish, jumper, playmaking, defense, strength, pace, rebounding and three are game estimates.
spec = """
LeBron_James 2009 CLE 23 11 99 85 93 97 94 99 90 82 run 开路先锋
LeBron_James 2020 LAL 23 19 95 87 99 88 97 86 92 85 pass 高位指挥
Kobe_Bryant 2000 LAL 8 17 96 88 82 94 79 98 77 79 drive 飞身切入
Kobe_Bryant 2009 LAL 24 10 93 99 87 95 86 90 80 87 clutch 关键后仰
Michael_Jordan 1988 CHI 23 18 99 94 87 99 89 99 81 68 drive 空中换手
Michael_Jordan 1996 CHI 23 * 96 99 84 98 95 91 88 88 mid 背身后仰
Shaquille_O’Neal 1995 ORL 32 08 98 60 70 91 96 85 97 35 run 禁区快下
Shaquille_O’Neal 2001 LAL 34 * 99 65 81 93 99 71 99 30 post 重锤低位
Stephen_Curry 2016 GSW 30 16 91 99 94 83 68 95 72 99 deep 超远发炮
Stephen_Curry 2022 GSW 30 20 92 97 91 87 80 91 77 97 cut 绕掩护投射
Kevin_Durant 2014 OKC 35 16 97 97 87 85 78 94 87 95 run 长步疾攻
Kevin_Durant 2017 GSW 35 20 95 98 84 94 85 89 91 92 guard 弱侧协防
Derrick_Rose 2011 CHI 1 17 97 83 91 81 82 99 68 80 drive 极速变向
Derrick_Rose 2021 NYK 4 21 85 90 88 77 76 85 64 86 mid 变速急停
Dwyane_Wade 2006 MIA 3 06 99 88 90 92 89 98 80 66 drive 迷踪步
Dwyane_Wade 2013 MIA 3 * 95 89 86 94 91 90 79 64 cut 弱侧空切
Tracy_McGrady 2003 ORL 1 18 97 96 87 86 82 97 83 94 deep 干拔远投
Tracy_McGrady 2008 HOU 1 * 88 92 94 84 86 85 81 82 pass 挡拆分球
Allen_Iverson 2001 PHI 3 08 95 92 85 84 63 99 65 82 drive 交叉突破
Allen_Iverson 2008 DEN 3 16 90 93 93 78 65 94 60 86 pass 突分串联
"""
teams=dict(zip('CLE LAL CHI ORL GSW OKC NYK MIA HOU PHI DEN'.split(),'骑士 湖人 公牛 魔术 勇士 雷霆 尼克斯 热火 火箭 76人 掘金'.split()))
finals={'LAL2020','LAL2009','CHI1996','LAL2001','GSW2022','GSW2017','MIA2006'}
archive=ZipFile(sys.argv[1])
def rows(name):
    with archive.open(name+'.csv') as reader:
        for r in csv.DictReader(io.TextIOWrapper(reader,encoding='utf-8-sig')):
            if r.get('lg','NBA')=='NBA' and int(r['season'])<=2022:
                yield r
def key(r):
    return r['player'].replace("'",'’'),r['season'],r['team']
pg={key(r):r for r in rows('Player Per Game')}
roles={key(r):r for r in rows('Player Play By Play')}
honors={}
for r in rows('End of Season Teams'):
    title={'All-NBA':'最佳阵容','All-Defense':'最佳防守阵容'}.get(r['type'])
    if title:
        honors.setdefault((r['player_id'],r['season']),[]).append(title+' 一二三'[int(r['number_tm'][0])]+'阵')
for r in rows('All-Star Selections'):
    honors.setdefault((r['player_id'],r['season']),[]).append('全明星入选')
for r in rows('Player Award Shares'):
    if r['winner']=='TRUE' and r['award'] in ('nba mvp','nba dpoy'):
        honors.setdefault((r['player_id'],r['season']),[]).append('常规赛 MVP' if r['award']=='nba mvp' else '最佳防守球员')
cards=[]
for row in spec.strip().splitlines():
    n,y,t,jersey,s,*rest=row.split()
    name=n.replace('_',' ')
    k=name,y,t
    r=pg[k]
    age=int(r['age'])
    season=str(int(y)-1)+'–'+y[-2:]
    cid=name+' · '+(season if s=='*' else '2K'+s)
    awards=honors.get((r['player_id'],y),[])[:]
    if t+y in finals: awards+=['总冠军','总决赛 MVP']
    if t+y in ['MIA2013','LAL2000']: awards+=['总冠军']
    if t+y in ['ORL1995','OKC2014','GSW2016','CHI1988','CHI1996','ORL2003','PHI2001']: awards+=['得分王']
    if t+y=='LAL2020': awards+=['助攻王']
    if t+y in ['PHI2001','CHI1988','GSW2016']: awards+=['抢断王']
    alt=[p for p in ['PG','SG','SF','PF','C'] if p!=r['pos'] and int(roles.get(k,{}).get(p.lower()+'_percent') or 0)>=12]
    if y=='2020': alt=['SF']
    per={a:float(r[a+'_per_game']) for a in ('pts','trb','ast','stl','blk','tov')}
    print(n,y,r['pos'],alt,awards,per['pts'])
    cards.append(dict(cardId=cid,playerId=''.join(c for c in name.lower() if c.isalpha()),name=name,
        season=season,year=int(y),team=teams[t],teamCode=t,age=age,number=int(jersey),positions=[r['pos']]+alt,
        perGame=per,games=int(r['g']),honors=awards,attributes=dict(zip('finish shot pass def strength speed boards three'.split(),map(int,rest[:8]))),
        trigger=rest[8],trait=rest[9],imageId=r['player_id']+'-'+t.lower()+'-'+y,
        source='NBA ABA BAA Stats · '+r['player_id']+' / '+t+' / '+y,verification='赛季统计与主位已核对 · 属性为游戏估值 · 号码和荣誉待复核'))
assert len(cards)==len({c['imageId'] for c in cards})==20
with open('data/seasons.js','w') as f:
    f.write('const seasonCards=[\n'+',\n'.join(json.dumps(c,ensure_ascii=False) for c in cards)+'\n];\n')
