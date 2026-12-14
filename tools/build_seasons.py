"""Build the season catalog. Pass an NBA ABA BAA Stats archive as argument."""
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
Yao_Ming 2003 HOU 11 12 86 83 68 86 83 65 86 36 cut 高位顺下
Yao_Ming 2009 HOU 11 16 96 92 74 92 97 54 94 40 post 低位翻身
Tim_Duncan 2003 SAS 21 25 98 92 86 98 96 79 98 49 post 擦板强攻
Tim_Duncan 2014 SAS 21 13 91 88 89 96 95 62 93 42 guard 沉退护筐
Dirk_Nowitzki 2003 DAL 41 14 88 95 76 78 79 83 91 94 deep 追身远射
Dirk_Nowitzki 2011 DAL 41 22 91 99 80 80 88 72 85 90 clutch 金鸡独立
Kevin_Garnett 2004 MIN 21 12 95 94 90 97 91 87 99 74 pass 高位策应
Kevin_Garnett 2008 BOS 5 06 93 92 84 99 95 79 92 63 guard 协防扫荡
Chris_Paul 2008 NOH 3 08 92 92 98 93 71 97 67 85 run 抢断快攻
Chris_Paul 2021 PHO 3 21 82 98 99 87 78 78 63 89 mid 蛇形急停
Steve_Nash 2003 DAL 13 22 84 94 93 68 61 92 52 96 deep 挡拆抢投
Steve_Nash 2006 PHO 13 15 89 98 99 67 65 89 61 97 pass 七秒调度
Vince_Carter 2001 TOR 15 21 99 90 80 85 85 98 81 91 drive 滑翔劈扣
Vince_Carter 2007 NJN 15 13 92 93 87 79 88 88 82 88 mid 急停跳投
James_Harden 2012 OKC 13 11 90 85 83 76 81 93 66 92 cut 弱侧接应
James_Harden 2018 HOU 13 18 96 96 97 79 92 89 77 97 deep 后撤步三分
Wilt_Chamberlain 1962 PHW 13 26 99 84 67 93 98 95 99 30 post 禁区强取
Wilt_Chamberlain 1967 PHI 13 11 97 75 94 97 99 88 98 30 pass 高位分配
Wilt_Chamberlain 1972 LAL 13 15 93 66 84 99 99 78 97 30 guard 篮下封锁
Wilt_Chamberlain 1973 LAL 13 - 95 62 85 96 98 72 96 30 cut 顺下接应
Giannis_Antetokounmpo 2019 MIL 34 19 98 79 89 94 94 99 96 70 run 长步反击
Giannis_Antetokounmpo 2021 MIL 34 15 99 82 86 97 98 95 95 69 drive 强突攻筐
Nikola_Jokic 2021 DEN 15 18 94 95 99 81 93 69 93 89 pass 弧顶发牌
Nikola_Jokic 2022 DEN 15 22 98 97 97 87 96 70 99 83 post 低位抛投
Magic_Johnson 1987 LAL 32 15 95 89 99 84 89 95 85 65 pass 快攻长传
Magic_Johnson 1990 LAL 32 11 91 92 98 82 93 88 88 89 deep 弧顶远投
Larry_Bird 1986 BOS 33 18 90 99 95 89 85 79 94 98 deep 接球远投
Larry_Bird 1984 BOS 33 14 93 96 91 93 88 84 97 75 clutch 末节攻坚
Hakeem_Olajuwon 1995 HOU 34 17 99 95 84 96 95 87 93 46 post 梦幻脚步
Hakeem_Olajuwon 1994 HOU 34 21 97 93 81 99 96 89 96 50 guard 禁区封盖
Bill_Russell 1962 BOS 6 06 91 71 79 99 95 93 99 30 guard 追身封盖
Bill_Russell 1969 BOS 6 23 79 67 91 97 94 82 96 30 pass 篮板长传
Karl_Malone 1990 UTA 32 19 98 86 74 86 98 92 95 48 run 铁臂快下
Karl_Malone 1997 UTA 32 23 95 96 86 93 99 81 93 47 mid 挡拆外弹
Kawhi_Leonard 2016 SAS 2 25 91 91 76 99 88 89 82 96 guard 侧翼封锁
Kawhi_Leonard 2019 TOR 2 10 96 98 83 95 94 86 88 89 clutch 底角绝杀
Charles_Barkley 1987 PHI 34 16 98 81 81 83 98 89 99 59 run 篮板推进
Charles_Barkley 1993 PHO 34 20 97 89 89 85 99 84 97 74 post 强力背打
Scottie_Pippen 1994 CHI 33 10 95 87 91 99 87 96 91 79 run 抢断反击
Scottie_Pippen 2000 POR 33 25 83 85 94 95 90 83 83 82 guard 协防轮转
David_Robinson 1992 SAS 50 16 96 84 76 99 95 94 96 39 guard 凌空拦截
David_Robinson 1999 SAS 50 12 90 85 74 96 97 78 92 35 cut 双塔顺下
John_Stockton 1990 UTA 12 26 87 91 99 94 70 93 53 89 pass 挡拆穿针
John_Stockton 1997 UTA 12 22 84 95 98 89 76 84 57 94 clutch 弧顶决胜
Ray_Allen 2001 MIL 34 25 93 94 85 78 78 93 73 98 drive 加速切入
Ray_Allen 2008 BOS 20 21 83 95 80 83 81 85 64 99 deep 无球绕出
Carmelo_Anthony 2007 DEN 15 16 96 92 79 76 89 91 77 76 drive 强侧突破
Carmelo_Anthony 2013 NYK 7 20 93 98 74 75 94 84 86 93 mid 三威胁干拔
Kobe_Bryant 2006 LAL 8 - 96 99 85 93 87 96 76 89 mid 连续干拔
Kobe_Bryant 2001 LAL 8 * 98 91 86 94 83 99 79 80 drive 滑翔突破
Kobe_Bryant 2010 LAL 24 25 92 99 87 94 89 88 80 85 clutch 末节接管
Kobe_Bryant 2014 LAL 24 14 77 85 90 72 82 68 73 65 pass 低位分球
Shaquille_O’Neal 2000 LAL 34 - 99 66 82 97 99 78 99 30 post 禁区霸主
Shaquille_O’Neal 1998 LAL 34 13 98 62 74 91 97 86 94 30 run 快下暴扣
Shaquille_O’Neal 2006 MIA 32 17 96 60 76 88 98 64 89 30 post 低位强打
Shaquille_O’Neal 2011 BOS 36 20 97 49 66 75 95 45 75 30 cut 掩护顺下
George_Gervin 1980 SAS 44 13 98 95 76 73 69 96 73 78 drive 冰人挑篮
George_Gervin 1982 SAS 44 08 95 98 74 70 72 91 68 60 mid 急停抛射
Michael_Jordan 1997 CHI 23 - 97 99 86 96 94 93 84 89 mid 低位后仰
Michael_Jordan 1990 CHI 23 22 99 95 90 97 90 99 87 87 run 长驱直入
LeBron_James 2012 MIA 6 - 99 88 92 99 98 97 94 82 drive 坦克突破
LeBron_James 2018 CLE 23 15 98 93 99 83 97 91 93 90 pass 跨场调度
Kareem_Abdul-Jabbar 1971 MIL 33 20 99 93 78 95 91 86 98 30 post 无解天勾
Kareem_Abdul-Jabbar 1985 LAL 33 - 95 96 84 85 90 65 80 30 clutch 老将定局
Michael_Jordan 1991 CHI 23 26 99 97 94 99 91 98 85 76 drive 空中拉杆
Michael_Jordan 1998 CHI 23 11 94 99 84 94 95 89 81 72 clutch 最后一投
Kareem_Abdul-Jabbar 1980 LAL 33 24 98 95 89 98 95 79 94 30 pass 高位传导
Kareem_Abdul-Jabbar 1974 MIL 33 08 97 94 86 97 94 84 96 30 guard 长臂护筐
"""
teams=dict(zip('CLE LAL CHI ORL GSW OKC NYK MIA HOU PHI DEN'.split(),'骑士 湖人 公牛 魔术 勇士 雷霆 尼克斯 热火 火箭 76人 掘金'.split()))
finals={'LAL2020','LAL2009','CHI1996','LAL2001','GSW2022','GSW2017','MIA2006'}
teams.update(SAS="马刺",DAL="独行侠",MIN="森林狼",BOS="凯尔特人",NOH="黄蜂（新奥尔良）",PHO="太阳",TOR="猛龙",NJN="篮网")
teams.update(PHW="费城勇士",MIL="雄鹿")
teams.update(UTA="爵士",POR="开拓者")
archive=ZipFile(sys.argv[1])
def rows(name):
    with archive.open(name+'.csv') as reader:
        for r in csv.DictReader(io.TextIOWrapper(reader,encoding='utf-8-sig')):
            if r.get('lg','NBA')=='NBA' and int(r['season'])<=2022:
                yield r
def key(r):
    return r["player"].replace("Jokić","Jokic").replace("'",'’'),r['season'],r['team']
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
    cid=name if s=="-" else name+" · "+(season if s=="*" else "2K"+s)
    awards=honors.get((r['player_id'],y),[])[:]
    if (n,y) in [("Kobe_Bryant","2010"),("Shaquille_O’Neal","2000"),("Michael_Jordan","1997"),("Michael_Jordan","1991"),("Michael_Jordan","1998"),("LeBron_James","2012"),("Kareem_Abdul-Jabbar","1971"),("Kareem_Abdul-Jabbar","1985")] or (t+y in finals and (n,y) not in [("Shaquille_O’Neal","2006"),("Kobe_Bryant","2001")]) or t+y in ["SAS2003","DAL2011","LAL1972","MIL2021","LAL1987","BOS1986","BOS1984","HOU1995","HOU1994","TOR2019"]: awards+=["总冠军","总决赛 MVP"]
    if (n,y) in [("Shaquille_O’Neal","2006"),("Kobe_Bryant","2001")] or t+y in ["LAL1980","PHI1967","BOS1962","BOS1969","SAS1999","SAS2014","BOS2008","MIA2013"]: awards+=['总冠军']
    if (n,y)==("Kobe_Bryant","2000"): awards.append("总冠军")
    if (n,y)==("Shaquille_O’Neal","2000"): awards.append("得分王")
    if t+y in ["LAL2006","SAS1980","SAS1982","CHI1997","CHI1990","CHI1991","CHI1998","MIL1971","PHW1962",'ORL1995','OKC2014','GSW2016','CHI1988','CHI1996','ORL2003','PHI2001']: awards+=['得分王']
    if t+y=='LAL2020': awards+=['助攻王']
    if t+y in ['PHI2001','CHI1988','GSW2016']: awards+=['抢断王']
    if t+y=="OKC2012": awards.append("最佳第六人")
    if t+y in ["HOU2018","NYK2013"]: awards.append("得分王")
    alt=[p for p in ['PG','SG','SF','PF','C'] if p!=r['pos'] and int(roles.get(k,{}).get(p.lower()+'_percent') or 0)>=12]
    if y=="2020": alt=['SF']
    per={a:float(r[a+"_per_game"]) if r.get(a+"_per_game") not in (None,"","NA") else None for a in ("pts","trb","ast","stl","blk","tov")}
    print(n,y,r['pos'],alt,awards,per['pts'])
    cards.append(dict(cardId=cid,playerId=''.join(c for c in name.lower() if c.isalpha()),name=name,
        season=season,year=int(y),team=teams[t],teamCode=t,age=age,number=int(jersey),positions=[r['pos']]+alt,
        perGame=per,games=int(r['g']),honors=awards,attributes=dict(zip('finish shot pass def strength speed boards three'.split(),map(int,rest[:8]))),
        trigger=rest[8],trait=rest[9],imageId=r['player_id']+'-'+t.lower()+'-'+y,
        source='NBA ABA BAA Stats · '+r['player_id']+' / '+t+' / '+y,verification='赛季统计与主位已核对 · 属性为游戏估值 · 号码和荣誉待复核'))
assert len(cards)==len({c['imageId'] for c in cards})==len(spec.strip().splitlines())
with open('data/seasons.js','w') as f:
    f.write('const seasonCards=[\n'+',\n'.join(json.dumps(c,ensure_ascii=False) for c in cards)+'\n];\n')
