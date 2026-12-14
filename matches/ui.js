const Matches=(()=>{
 const root=document.getElementById('matches');
 const rules=[
  ['平民之战','仅限普通卡',c=>c.rarity!=='普通'&&'不是普通卡',79],
  ['紫金王朝','仅限湖人球员',c=>c.data[1]!=='湖人'&&'不属于湖人',93],
  ['薪资专家','首发总评分 ≤ 420',null,85],
  ['单核带队','最多一张 GOAT 卡',null,95],
  ['稀有军团','仅限普通、稀有卡',c=>RANK[c.rarity]>2&&'品质超过稀有',83],
  ['百花齐放','五名首发来自不同球队',c=>c.data[1]==='NBA历史'&&'缺少球队记录',91],
  ['复古篮球','赛季结束年份早于 2000',c=>!edition(c)?'赛季未核实':edition(c)[0]>=2000&&'版本不早于 2000 年',88],
  ['青春风暴','赛季年龄 ≤ 23 岁',c=>!Number.isInteger(edition(c)?.[1])?'缺少可核实的赛季年龄':edition(c)[1]>23&&'年龄超过 23 岁',86],
  ['一城一队','五张卡须标注同一支球队',c=>c.data[1]==='NBA历史'&&'缺少版本球队',90],
  ['九十年代','仅赛季结束年 1990–1999 的版本',c=>!edition(c)?'赛季未核实':(edition(c)[0]<1990||edition(c)[0]>1999)&&'不是 90 年代版本',89],
  ['国际纵队','地区资料明确且不为美国的球员',c=>!region(c)?'缺少地区记录':region(c)==='USA'&&'地区记录为美国',85]
 ];
 const region=c=>Album.facts(c.data).country;
 const edition=c=>matchEditions[c.id];
 const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
 const logo=t=>document.documentElement.dataset.edition==='community'
  ?`<span class="crest monogram" aria-label="${t.name}">${t.code}</span>`
  :`<img class="crest" src="${assetURL('matches/logos/'+t.code+'.svg')}" alt="${t.name}">`;
 const season=t=>(t.year-1)+'–'+String(t.year).slice(-2);
 const stars=n=>'★'.repeat(n)+'☆'.repeat(3-n);
 const btn=(text,cmd,cls='',disabled=false)=>`<button class="${cls}" data-op="${cmd}" ${disabled?'disabled':''}>${text}</button>`;
 let weekly=false,index=-1,game=null,timer,shownWeek=weekNumber(),tactic=0;
 function progress(){
  return state.matches??={stars:[],wins:{},squads:{}};
 }
 function layout(){
  const m=progress();
  return weekly?(m.squads[index]??={...state.lineup}):state.lineup;
 }
 function check(slots,rule){
  const all=new Map(ownedPlayers().map(c=>[String(c.uid),c]));
  const errors=[],cards=[],used=new Map(),teams=new Map();
  for(const [i,pos] of POS.entries()){
   const c=all.get(String(slots[pos]));
   if(!c){errors.push(pos+(slots[pos]?' 卡牌已失效或等待名单载入':' 尚未选择'));continue}
   cards.push(c);
   const label=cardLabel(c.id),key=athleteKey(c.data);
   if(used.has(key))errors.push(label+' 与 '+used.get(key)+' 是同一球员');
   used.set(key,label);
   if(!eligiblePositions(c.data).includes(pos))errors.push(label+' 不能担任 '+pos);
   const issue=rules[rule]?.[2]?.(c);
   if(issue)errors.push(label+' · '+issue);
   const team=c.data[1];
   if(rule===5&&teams.has(team))errors.push(teams.get(team)+' 与 '+label+' 同属'+team);
   teams.set(team,label);
  }
  if(rule===8&&teams.size>1)errors.push('须为同一球队：'+cards.map(c=>cardLabel(c.id)+'（'+c.data[1]+'）').join('、'));
  const total=cards.reduce((v,c)=>v+getOVR(c),0);
  if(rule===2&&total>420)errors.push('总评分超出 '+(total-420)+' 分：'+cards.map(c=>cardLabel(c.id)+' '+getOVR(c)).join('、'));
  const goats=cards.filter(c=>c.rarity==='GOAT');
  if(rule===3&&goats.length>1)errors.push('仅可保留一名 GOAT：'+goats.map(c=>cardLabel(c.id)).join('、'));
  return {cards,total,errors,all};
 }
 function countdown(){
  const sec=Math.max(0,Math.ceil((Date.UTC(1970,0,5)+(shownWeek+1)*604800000-Date.now())/1000));
  return Math.floor(sec/86400)+' 天 '+[3600,60,1].map((d,i)=>String(Math.floor(sec/d)%(i?60:24)).padStart(2,'0')).join(':');
 }
 function map(){
  const m=progress();
  shownWeek=weekNumber();
  const ids=weekIds(shownWeek);
  const count=ids.filter(i=>m.wins[i]===shownWeek).length;
  const inactive=rules.map((_,i)=>i).filter(i=>!ids.includes(i)&&Object.values(m.squads[i]||{}).some(Boolean));
  return `${m.ballot?.some(x=>x[1])?`<details><summary>上次我的评分 · 本机</summary>${m.ballot.filter(x=>x[1]).map(([name,n])=>esc(name)+' · '+Number(n)+' 分').join('<br>')}</details>`:''}
  <div class="section-head"><h2>比赛中心</h2><span class="muted">历史征服 · 每周挑战</span></div>
   <div class="action-row">${btn('历史征服','history',weekly?'secondary':'')}${btn('限制阵容挑战','weekly',weekly?'':'secondary')}</div>`+
  dailyTrack(m)+
  (weekly?`<div class="matchNote">每周一 00:00 UTC 轮换 · 本周 ${count}/3<br>距离轮换 <b id="matchClock">${countdown()}</b></div>
   ${inactive.length?`<details><summary>管理未开放挑战的阵容 · ${inactive.length}</summary><p>清空后可解除这些卡的阵容保护，卡牌保留。</p>${inactive.map(i=>btn('清空「'+rules[i][0]+'」','release:'+i,'secondary')).join(' ')}</details>`:''}
   ${track('本周全胜宝箱',count,sweep[0],m.sweep===shownWeek?'✓ 已到账':'三项首胜额外获得 '+money(sweep[1],sweep[2]))}
   <div class="chapters">${ids.map(i=>`<article class="panel"><span class="eyebrow">WEEKLY / ${String(i+1).padStart(2,'0')}</span><h3>${rules[i][0]}</h3><p>${rules[i][1]}</p><p>${m.wins[i]===shownWeek?'✓ 已获首胜奖励':'本周首胜 · 750 金币 + 8 钻石'}</p>${btn('配置挑战阵容','go:'+i)}</article>`).join('')}</div>`:
   `<div class="matchNote">总星数 ${m.stars.reduce((a,b)=>a+(b||0),0)} / 36 · 每颗新星 300 金币 + 3 钻石<br>★ 获胜　★★ 净胜 10 分　★★★ 净胜 10 分且助攻 20 次</div>`+
   ['1986–1996 · 王朝序章','1999–2008 · 世纪交锋','2013–2023 · 现代巅峰'].map((chapter,k)=>`<h3>第 ${k+1} 章 · ${chapter}</h3>${chapterTrack(m,k)}<div class="chapters">${classicTeams.slice(k*4,k*4+4).map((t,j)=>{
    const i=k*4+j,locked=i>0&&!m.stars[i-1],n=m.stars[i]||0;
    return `<article class="panel ${locked?'locked':''}">${logo(t)}<div class="eyebrow">${season(t)}</div><h3>${t.name}</h3>难度 ${i+1}/12 · <b class="stars">${stars(n)}</b><p>${n===3?'星奖已领完':'剩余 '+(3-n)*300+' 金币 · '+(3-n)*3+' 钻石'}</p>${btn(locked?'🔒 先赢上一关':n?'再次挑战':'查看对阵','go:'+i,'',locked)}</article>`;
   }).join('')}</div>`).join(''));
 }
 function opponent(){
  return classicTeams[weekly?(shownWeek+index)%classicTeams.length:index];
 }
 function choices(){
  return tactics.map((s,i)=>btn(s,'tactic:'+i,tactic===i?'':'secondary')).join('');
 }
 function prepare(v){
  let chem=0;
  const roster=v.cards.map((c,i)=>{
   const p=c.data,a=cardAttributes(c,p);
   chem+=v.cards.slice(i+1).filter(x=>p[1]!=='NBA历史'&&x.data[1]===p[1]).length;
   if(p[2]===POS[i])chem+=.4;
   const boosts=[[0,-7,7,0,3],[3,-5,2,0,6],[2,0,0,2,2],[1,5,-2,3,-2],[3,8,-4,6,-9]][i];
   return [c.id,...a.map((x,j)=>x+boosts[j])];
  });
  chem=Math.min(7,chem);
  const level=weekly?rules[index][3]:historyLevel(index);
  const defense=classicRoster(opponent(),level);
  // Same five attributes and chemistry for both teams, before temporary bonuses.
  const power=(rows,bonus)=>Math.round(rows.reduce((n,p)=>n+p.slice(1).reduce((a,b)=>a+b,0),0)/25+bonus);
  const away=power(defense,3),home=power(roster,chem);
  return {roster,chem,defense,home,away,underdog:away-home>=3};
 }
 function scouting(t,v){
  const [plan,notes]=scouts[t.year];
  const strength=v.errors.length?null:prepare(v);
  return `<div class="scout"><div class="eyebrow">赛前球探报告</div>
   <strong>对手 · ${tactics[plan]}</strong><div>${notes}</div>
   <b>建议应对 · ${tactics[counters.indexOf(plan)]}</b>
   <small>克制能小幅提高命中率并干扰对方投篮。体力、阵容和手感仍会影响结果。</small>
   ${strength?`<small>综合实力（五项属性均值 + 默契）　我方 ${strength.home} / 对手 ${strength.away}<br>${strength.underdog?'★ 本场获胜计入「以弱胜强」':'落后至少 3 点并获胜可累积「以弱胜强」'}</small>`:''}</div>`;
 }
 function hint(){return tacticalHint(tactic,scouts[opponent().year][0])}
 function preview(){
  const t=opponent(),slots=layout(),v=check(slots,weekly?index:-1);
  const options=[...v.all.values()].sort((a,b)=>getOVR(b)-getOVR(a));
  return `${btn('‹ 返回赛程','back','secondary')}
   <h2>${weekly?rules[index][0]:'第 '+(index+1)+' 关 · 历史征服'}</h2>
   <div class="panel opponent">${logo(t)}<b>${season(t)} ${t.name}</b><p>${historyNotes[t.year]}</p><p>${t.five.map((p,i)=>POS[i]+' '+p[0]).join(' · ')}</p><details><summary>查看其他赛季出场球员</summary>${t.others.join('、')}</details></div>
   ${scouting(t,v)}
   <h3>${weekly?'独立阵容 · 自动保存':'梦幻阵容'}　${v.total} OVR</h3>
   ${weekly?`<p>${rules[index][1]} · ${progress().wins[index]===shownWeek?'本周已领奖':'首胜 750 金币 + 8 钻石'}</p>
   ${index===10?'<p class="muted">采用 NBA Players 资料表的 country 栏，仅作游戏地区分类，未知不可用。</p>':''}
   ${[6,7,9].includes(index)?'<p class="muted">无年份基础卡使用该队最早可核实赛季，赛季卡按对应结束年份核对。无可靠记录不可参赛。</p>':''}
   ${btn('复制梦幻阵容','copy','secondary')} ${btn('清空本阵容','clear','secondary')}` :btn('编辑首发','edit','secondary')}
   <div class="matchSlots">${POS.map(pos=>{
    const c=v.all.get(String(slots[pos]));
    const label=x=>esc(cardLabel(x.id))+' · '+getOVR(x)+' · '+x.rarity+' · '+x.data[1]+(weekly&&index===10?' · '+(region(x)||'未知地区'):'')+(weekly&&[6,7,9].includes(index)?(edition(x)?' · '+edition(x)[0]+' 年 / '+edition(x)[1]+' 岁':' · 资料缺失'):'');
    return `<label><b>${pos}</b>${weekly?`<select data-slot="${pos}"><option value="">选择球员</option>${options.filter(x=>eligiblePositions(x.data).includes(pos)||x===c).map(x=>{
      const invalid=rules[index][2]?.(x)||v.cards.some(y=>x!==c&&y!==c&&athleteKey(y.data)===athleteKey(x.data));
      return `<option value="${x.uid}" ${x===c?'selected':''} ${invalid&&x!==c?'disabled':''}>${label(x)}${invalid?' · 不可用':''}</option>`;
    }).join('')}</select>`:c?label(c):'空缺'}</label>`;
   }).join('')}</div>
   <p class="issues">${v.errors.map(esc).join('<br>')||'✓ 符合参赛条件'}</p>
   <p>经典组合 · ${links(v.cards).active.map(g=>g.title).join(' / ')||'暂未激活'}</p>
   <h3>首发战术</h3><div class="action-row" id="matchTactics">${choices()}</div><small id="playHint" aria-live="polite">${hint()}</small>
   <div class="action-row">${btn('动态比赛','live','',!!v.errors.length)}${btn('快速模拟','quick','secondary',!!v.errors.length)}</div>`;
 }
 function render(){
  root.dataset.day=today();
  root.innerHTML=game?broadcast():index<0?map():preview();
 }
 function start(quick){
  if(game||index<0)return;
  if(weekly?shownWeek!==weekNumber()||!weekIds().includes(index):index&&!progress().stars[index-1]){
   index=-1;render();return;
  }
  const v=check(layout(),weekly?index:-1);
  if(v.errors.length){render();return}
  const {roster,chem,defense,underdog}=prepare(v);
  game=newGame(squad(roster,tactic,chem),squad(defense,scouts[opponent().year][0],3));
  game.underdog=underdog;
  game.starters=v.cards.map(c=>c.uid);
  game.teams[0].effects=links(v.cards).effects;
  game.teams[0].players.forEach((p,i)=>{
   const card=v.cards[i],profile=Versions.lookup(card.id);
   p.cardId=card.id;p.name=cardLabel(card.id);p.tier=card.rarity;
   if(profile)p.profile={...Versions.ratings(profile,card.level),trigger:profile.trigger,trait:profile.trait};
  });
  root.scrollIntoView({block:'start'});
  if(quick)finishFast();
  else{render();timer=setInterval(tick,480)}
 }
 const dailyCount=m=>m.daily?.day===today()?m.daily.count:0;
 const today=()=>new Date().toISOString().slice(0,10);
 const prizes=[[6,450,6],[12,900,12]];
 const sweep=[3,800,12];
 const money=Career.amount;
 const chapterStars=(m,k)=>m.stars.slice(k*4,k*4+4).reduce((sum,n)=>sum+(n||0),0);
 function track(label,value,max,detail){
  return `<div class="prizeTrack"><strong>${label}</strong><b>${value} / ${max}</b>
   <progress value="${value}" max="${max}" aria-label="${label}"></progress><small>${detail}</small></div>`;
 }
 const goals=[
  ['pass','单场 20 助攻',150,2,(_,assists)=>assists>=20],
  ['three','单场命中 10 记三分',150,2,team=>team.players.reduce((n,p)=>n+p.trey,0)>=10],
  ['coach','过半进攻回合对位有利并获胜',200,3,(team,_,win)=>win&&team.favorable>team.attackCount/2]
 ];
 const skills=m=>m.skills?.day===today()?m.skills.claimed:[];
 function dailyTrack(m){
  const n=dailyCount(m),done=skills(m);
  return track('每日出赛',n,3,'每场胜利 80 金币，落败 30 金币。'+(n===3?'今日出赛加奖已领完。':'前 3 场每场另得 150 金币。'))+
   `<details class="goals"><summary>每日技术挑战 · ${done.length}/3</summary>
    ${goals.map(([key,label,c,d])=>`<div>${label}<b>${done.includes(key)?'✓ 已到账':money(c,d)}</b></div>`).join('')}
    <small>历史征服与限制挑战共享，每项每天一次，可同时达成。UTC 零点刷新。</small></details>
   <details class="goals"><summary>比赛生涯 · ${Career.upcoming(state)}</summary>${Career.board(state)}</details>`;
 }
 const cleared=(m,k)=>[0,1,2,3].every(j=>m.stars[k*4+j]>0);
 function chapterTrack(m,k){
  const n=chapterStars(m,k);
  return track(n===12?'🏆 章节满星':'章节星奖',n,12,prizes.map(([target,c,g])=>
   target+' 星 '+(m.bonuses?.[k+':'+target]?'✓ 已领':money(c,g)+(n>=target?'（下场结算）':''))).join('　')+'　四关全胜 '+(m.bonuses?.[k+':clear']?'✓ 已领':money(600,6)+(cleared(m,k)?'（下场结算）':'')));
 }
 function settle(){
  const g=game;
  if(!g.done||g.result)return;
  const [home,away]=g.teams,margin=home.points-away.points;
  const assists=home.players.reduce((n,p)=>n+p.ast,0);
  const earned=starsFor(margin,assists),m=progress();
  const lines=[];
  let coins=0,gems=0,hint='';
  function add(label,c,d){
   lines.push(`<li><span>${label}</span><strong>+${money(c,d)}</strong></li>`);
   coins+=c;gems+=d;
  }
  if(weekly&&shownWeek!==weekNumber()){g.result='本周已结束，未发放奖励';return}
  const win=margin>0,upset=win&&g.underdog;
  add(win?'赢球奖励':'完赛奖励',win?80:30,0);
  Career.record(state,{win,upset,assists},add);
  const claimed=skills(m);
  for(const [key,label,c,d,test] of goals){
   if(!claimed.includes(key)&&test(home,assists,win)){
    claimed.push(key);
    add('每日 · '+({coach:'战术制胜',pass:'20 助攻',three:'10 记三分'})[key],c,d);
   }
  }
  m.skills={day:today(),claimed};
  const count=dailyCount(m);
  if(count<3){
   m.daily={day:today(),count:count+1};
   add('今日出赛 '+(count+1)+'/3',150,0);
  }
  if(weekly){
   if(earned&&m.wins[index]!==shownWeek){
    m.wins[index]=shownWeek;
    add('挑战首胜',750,8);
   }
   const left=weekIds(shownWeek).filter(i=>m.wins[i]!==shownWeek);
   if(!left.length&&m.sweep!==shownWeek){
    m.sweep=shownWeek;
    add('本周全胜宝箱',sweep[1],sweep[2]);
   }
   hint=left.length?'再拿 '+left.length+' 项首胜，解锁全胜宝箱':'🏆 本周三项挑战全部完成';
  }else{
   const best=m.stars[index]||0;
   if(earned>best){
    const delta=earned-best;
    m.stars[index]=earned;
    add('新增 '+delta+' 星',delta*300,delta*3);
   }
   m.bonuses??={};
   for(let k=0;k<3;k++){
    const key=k+':clear';
    if(cleared(m,k)&&!m.bonuses[key]){
     m.bonuses[key]=true;
     add('第 '+(k+1)+' 章通关',600,6);
    }
   }
   for(let k=0;k<3;k++)for(const [target,c,d] of prizes){
    const key=k+':'+target;
    if(chapterStars(m,k)>=target&&!m.bonuses[key]){
     m.bonuses[key]=true;
     add('第 '+(k+1)+' 章 '+target+' 星',c,d);
    }
   }
   const goal=Math.max(best,earned);
   const needs=[];
   if(margin<=0)needs.push('拿下胜利');
   if(goal>=1&&margin<10)needs.push('净胜 10 分');
   if(goal>=2&&assists<20)needs.push('送出 20 次助攻');
   hint=(margin>0?'本场净胜 ':'本场落后 ')+Math.abs(margin)+' 分 · '+assists+' 助攻<br>'+
    (goal===3?'🏆 本关已满星':'下一颗星目标 · '+needs.join('、'));
   if(!best&&earned&&index<11)hint+=' <br>已解锁 '+season(classicTeams[index+1])+' '+classicTeams[index+1].name;
  }
  const leader=home.players.reduce((a,b)=>a.pts>=b.pts?a:b);
  g.result=`<div class="prizeResult" role="status"><strong>${upset?'以弱胜强':earned?'胜利':'再接再厉'} ${weekly?'':stars(earned)}</strong>
   ${coins?`<div class="payout">已到账　+${money(coins,gems)}</div><ul>${lines.join('')}</ul>`:''}
   <div class="nextGoal">${Career.upcoming(state)}</div>
   <div class="tacticRecap">我方有利对位 ${home.favorable} / ${home.attackCount} 个进攻回合<br>战术克制改变投篮结果<br>我方获益 ${home.tipped} 球 / 对手获益 ${away.tipped} 球</div>
   ${!earned?'队内得分王 · '+esc(leader.name)+' '+leader.pts+' 分<br>':''}${hint}</div>`;
  state.coins+=coins;state.gems+=gems;
  save();
 }
 function tick(){
  playPossession(game);
  if(game.done){clearInterval(timer);settle()}
  if(!root.classList.contains('active'))return;
  if(game.done){render();root.scrollIntoView();return}
  // Keep the live controls and the horizontal position of both stat tables.
  const next=document.createElement('template');
  next.innerHTML=broadcast();
  const selectors='.scoreboard,.commentary,.tableWrap, .teamRates';
  const updates=next.content.querySelectorAll(selectors);
  root.querySelectorAll(selectors).forEach((el,i)=>el.innerHTML=updates[i].innerHTML);
 }
 function finishFast(){
  clearInterval(timer);
  while(!game.done)playPossession(game);
  settle();render();root.scrollIntoView();
 }
 const pct=(made,total)=>total?made+'/'+total+' · '+Math.round(100*made/total)+'%':'0/0 · —';
 function box(team,title){
  const sum=k=>team.players.reduce((n,p)=>n+p[k],0);
  return `<h3>${title}</h3><p class="teamRates">投篮 ${pct(sum('fg'),sum('fga'))}　 三分 ${pct(sum('trey'),sum('tpa'))}</p>
  <div class="tableWrap"><table><thead><tr>${['球员','得分','篮板','助攻','抢断','盖帽','失误','投篮','三分','体力'].map(x=>'<th>'+x+'</th>').join('')}</tr></thead>
  <tbody>${team.players.map(p=>`<tr><td>${POS[p.i]} · ${esc(p.name)}</td><td>${p.pts}</td><td>${p.reb}</td><td>${p.ast}</td><td>${p.stl}</td><td>${p.blk}</td><td>${p.to}</td><td>${pct(p.fg,p.fga)}</td><td>${pct(p.trey,p.tpa)}</td><td>${Math.round(p.energy)}%</td></tr>`).join('')}</tbody></table></div>`;
 }
 function broadcast(){
  const t=opponent(),g=game,[a,b]=g.teams;
  return `<div class="scoreboard"><div class="eyebrow">${g.done?'FINAL':'● LIVE'}　${clockText(g)}</div>
   <div class="scoreRow"><div><strong>FC</strong>梦幻首发</div><b>${a.points} : ${b.points}</b><div>${logo(t)}${t.name}</div></div>
   <small>${season(t)} · 对手战术 / ${tactics[b.tactic]}</small>
   ${g.done?'':`<p id="playHint" aria-live="polite">${hint()}</p>
   <small>${weekly?rules[index][0]:'实时目标 · 净胜 '+(a.points-b.points)+' / 10　助攻 '+a.players.reduce((s,p)=>s+p.ast,0)+' / 20'}</small>`}</div>
   ${g.done?`<div class="matchNote">${g.result}<p>全场最佳 · ${esc(g.mvp.name)}　${g.mvp.pts} 分 / ${g.mvp.reb} 篮板 / ${g.mvp.ast} 助攻</p>${!weekly&&a.points>b.points&&index<11?btn('下一关','go:'+(index+1)):''} ${btn('返回赛程','back','secondary')} ${btn('再战一场','again','secondary')} ${btn('生成战报','report')}</div>`:
   `<div id="matchTactics" class="action-row">${choices()}${btn('快速结束','quick')}${btn(g.paused?'继续':'暂停','pause','secondary')}</div>`}
   <div class="commentary">${g.log.slice(0,g.done?g.log.length:5).map(e=>`<div>${e.side==null?'◆':e.side?t.name:'我方'}　${esc(e.text)}</div>`).join('')||'双方就位，等待开球'}</div>
   ${g.done?reviews(g,t.name,pct):''}
   ${box(a,'梦幻首发')+box(b,t.name)}`;
 }
 root.onchange=e=>{
  if(e.target.hasAttribute('data-vote')&&game?.done){
   const id=Number(e.target.dataset.vote);
   game.votes??={};
   game.votes[id]=Number(e.target.value);
   progress().ballot=game.teams.flatMap(t=>t.players).map((p,i)=>[p.name,game.votes[i]||0]);
   persist();return;
  }
  const pos=e.target.dataset.slot;
  if(!weekly||index<0||game||!POS.includes(pos))return;
  layout()[pos]=e.target.value;
  save();render();
 };
 root.onclick=e=>{
  const op=e.target.closest('[data-op]')?.dataset.op;
  if(!op)return;
  const [cmd,num]=op.split(':');
  if(cmd==='report'&&game?.done){
   const [a,b]=game.teams;
   const margin=a.points-b.points;
   const n=starsFor(margin,a.players.reduce((sum,p)=>sum+p.ast,0));
   const t=opponent();
   const verdict=weekly?rules[index][0]+' · '+(game.result.includes('本周已结束')?'已过期':margin>0?'挑战成功':'挑战未完成'):'历史征服 · 第 '+(index+1)+' 关    '+stars(n);
   Posters.report(game,season(t)+' '+t.name,verdict);
   return;
  }
  if(cmd==='tactic'){
   tactic=Number(num);
   if(game){
    game.teams[0].tactic=tactic;
    game.log.unshift({text:clockText(game)+' · 我方调整为'+tactics[tactic]});
   }
   document.getElementById('playHint').textContent=hint();
   document.getElementById('matchTactics').querySelectorAll('[data-op^="tactic:"]').forEach((b,i)=>b.classList.toggle('secondary',i!==tactic));
   return;
  }
  if(cmd==='pause'){
   game.paused=!game.paused;
   clearInterval(timer);if(!game.paused)timer=setInterval(tick,480);
  }
  if(cmd==='history'||cmd==='weekly'){weekly=cmd==='weekly';index=-1}
  if(cmd==='go'){game=null;index=Number(num)}
  if(cmd==='back'||cmd==='again'){
   game=null;
   if(cmd==='back'||weekly&&weekNumber()!==shownWeek)index=-1;
  }
  if(cmd==='edit'){switchTab('lineup');return}
  if(cmd==='release'&&weekly&&confirm('确认清空这项挑战的已保存首发？球员仍在收藏中。')){
   progress().squads[Number(num)]={};save();
  }
  if(cmd==='clear'&&weekly){progress().squads[index]={};save()}
  if(cmd==='copy'){progress().squads[index]={...state.lineup};save()}
  if(cmd==='live'||cmd==='quick'){if(game)finishFast();else start(cmd==='quick');return}
  render();
  if(['go','again','back'].includes(cmd))root.scrollIntoView({block:'start'});
 };
 setInterval(()=>{
  const el=document.getElementById('matchClock');
  if(index<0&&root.classList.contains('active')&&(weekNumber()!==shownWeek||root.dataset.day!==today()))render();
  else if(el)el.textContent=countdown()
 },1000);
 return {render,check,playing:()=>game&&!game.done?game.starters:[]};
})();
