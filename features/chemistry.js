const pairings=[
 {"title": "OK组合", "team": "湖人", "year": 2001, "years": [1997, 1998, 1999, 2000, 2001, 2002, 2003, 2004], "players": [["Kobe Bryant", "SG", 94, 22], ["Shaquille O’Neal", "C", 94, 28]], "effects": {"inside": 2, "clutch": 2}},
 {"title": "水花兄弟", "team": "勇士", "year": 2017, "years": [2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2022, 2023, 2024], "players": [["Stephen Curry", "PG", 94, 28], ["Klay Thompson", "SG", 91, 26]], "effects": {"three": 2, "cut": 2}},
 {"title": "GDP组合", "team": "马刺", "year": 2014, "years": [2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016], "players": [["Tim Duncan", "PF", 92, 37], ["Manu Ginobili", "SG", 88, 36], ["Tony Parker", "PG", 91, 31]], "effects": {"pass": 2, "steady": 2}},
 {"title": "公牛双子星", "team": "公牛", "year": 1996, "years": [1988, 1989, 1990, 1991, 1992, 1993, 1995, 1996, 1997, 1998], "players": [["Michael Jordan", "SG", 94, 32], ["Scottie Pippen", "SF", 93, 30]], "effects": {"def": 2, "break": 2}},
 {"title": "热火三巨头", "team": "热火", "year": 2013, "years": [2011, 2012, 2013, 2014], "players": [["LeBron James", "SF", 94, 28], ["Dwyane Wade", "SG", 92, 31], ["Chris Bosh", "PF", 89, 28]], "effects": {"drive": 2, "break": 2}},
 {"title": "雷霆三少", "team": "雷霆", "year": 2012, "years": [2010, 2011, 2012], "players": [["Kevin Durant", "SF", 94, 23], ["Russell Westbrook", "PG", 91, 23], ["James Harden", "SG", 87, 22]], "effects": {"score": 2, "three": 1}},
 {"title": "凯尔特人三巨头", "team": "凯尔特人", "year": 2008, "years": [2008, 2009, 2010, 2011, 2012], "players": [["Kevin Garnett", "PF", 94, 31], ["Paul Pierce", "SF", 92, 30], ["Ray Allen", "SG", 90, 32]], "effects": {"def": 2, "three": 2}},
 {"title": "爵士双煞", "team": "爵士", "year": 1998, "years": [1986, 1987, 1988, 1989, 1990, 1991, 1992, 1993, 1994, 1995, 1996, 1997, 1998, 1999, 2000, 2001, 2002, 2003], "players": [["John Stockton", "PG", 92, 35], ["Karl Malone", "PF", 94, 34]], "effects": {"pick": 2, "pass": 2}},
 {"title": "空接之城", "team": "快船", "year": 2014, "years": [2012, 2013, 2014, 2015, 2016, 2017], "players": [["Chris Paul", "PG", 93, 28], ["Blake Griffin", "PF", 91, 24], ["DeAndre Jordan", "C", 87, 25]], "effects": {"lob": 2, "inside": 2}},
 {"title": "姚麦组合", "team": "火箭", "year": 2008, "years": [2005, 2006, 2007, 2008, 2009], "players": [["Yao Ming", "C", 91, 27], ["Tracy McGrady", "SG", 92, 28]], "effects": {"inside": 2, "three": 2}},
 {"title": "丹佛双核", "team": "掘金", "year": 2023, "years": [2017, 2018, 2019, 2020, 2021, 2023, 2024, 2025, 2026], "players": [["Nikola Jokic", "C", 94, 27], ["Jamal Murray", "PG", 90, 25]], "effects": {"pick": 2, "pass": 2}},
 {"title": "达拉斯双星", "team": "独行侠", "year": 2011, "years": [2008, 2009, 2010, 2011, 2012], "players": [["Dirk Nowitzki", "PF", 94, 32], ["Jason Kidd", "PG", 87, 37]], "effects": {"three": 2, "pass": 2}}
];
const effectNames={inside:'内线',clutch:'关键球',three:'三分',cut:'无球',pass:'组织',steady:'控失误',def:'防守',break:'转换',drive:'突破',score:'得分',pick:'挡拆',lob:'空接'};
function seasonLabel(y){return (y-1)+'–'+String(y).slice(-2)}
function setupPairs(){
 for(const group of pairings){
  for(const [name,pos,ovr,age] of group.players){
   const id=name+' · '+seasonLabel(group.year);
   DB.push([id,group.team,pos,ovr,rarityByOVR(ovr),'🏀',name,seasonLabel(group.year)+' · 经典搭档',[],group.year]);
   matchEditions[id]=[group.year,age];
  }
 }
}
function compatible(c,group,name){
 const p=c.data;
 if(p[1]!==group.team||photoKey(p[6])!==photoKey(name))return false;
 // Unversioned cards can represent their team's era. Dated cards must be in a shared season.
 return p[7]==='现役/经典基础卡'||group.years.includes(matchEditions[c.id]?.[0]);
}
function links(cards){
 const active=pairings.filter(g=>g.players.every(([name])=>cards.some(c=>compatible(c,g,name))));
 const effects={};
 for(const g of active)for(const [key,n] of Object.entries(g.effects))effects[key]=Math.min(4,(effects[key]||0)+n);
 return {active,effects};
}
function showPairs(cards){
 const box=document.getElementById('pairings');
 const {active}=links(cards);
 const text=g=>Object.entries(g.effects).map(([name,n])=>effectNames[name]+' +'+n).join(' · ');
 const row=g=>`<div class="pair ${active.includes(g)?'lit':''}"><b>${active.includes(g)?'✓ 已激活':'待组合'} · ${g.title}</b>
 <p>${g.team} · ${g.years.map(seasonLabel).join('、')}</p>
 <p>${g.players.map(([n])=>(cards.some(c=>compatible(c,g,n))?'✓ ':'○ ')+n).join(' / ')}</p><strong>${text(g)}</strong></div>`;
 box.innerHTML=`<h3>经典组合 · ${active.length}/12</h3><div class="duos">${active.map(row).join('')}</div>
 <details><summary>查看激活条件和未激活组合</summary>
 <p class="muted">首发须为指定球队的基础卡或所列共同出场赛季卡。比赛中全队触发，单回合进攻加成最高 +4，防守与控失误各最高 +4，不改变卡面评分。</p>
 <div class="duos">${pairings.filter(g=>!active.includes(g)).map(row).join('')}</div></details>`;
}
