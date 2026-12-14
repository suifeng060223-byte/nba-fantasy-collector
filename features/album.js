const Album=(()=>{
 const filters={club:'',era:'',rarity:'',draft:'',award:'',have:''};
 const counts=new Map();
 const career=p=>careers[athleteKey(p)]||[[],[],null,null,0];
 function remember(){
  state.album??={};
  for(const c of state.owned){
   const rating=getOVR(c);
   if(rating>(state.album[c.id]||0))state.album[c.id]=rating;
  }
 }
 function facts(p){
  if(counts.has(p[0]))return counts.get(p[0]);
  const [teams,eras,draft,country,mvp]=career(p);
  const year=p[9]||matchEditions[p[0]]?.[0];
  const champ=classicTeams.filter(t=>t.five.some(([n])=>photoKey(n)===athleteKey(p)));
  const v=Versions.lookup(p[0]);
  const info=v?{teams:[v.team],eras:[Math.floor(v.year/10)*10],draft,country,year,
   mvp:v.honors.includes('常规赛 MVP'),champ:v.honors.includes('总冠军')?[{year:v.year,code:v.teamCode}]:[]}
   :{teams,eras,draft,country,mvp,champ,year};
  counts.set(p[0],info);
  return info;
 }
 const targets=[
  ['紫金收藏家',8,ps=>ps.filter(p=>p[1]==='湖人'),'湖人版本 · 不同球员'],
  ['绿军传奇',3,ps=>ps.filter(p=>p[1]==='凯尔特人'&&facts(p).champ.some(t=>t.code==='BOS')),'绿军冠军首发 · 不同球员'],
  ['黄金一代',4,ps=>ps.filter(p=>facts(p).draft===1996),'1996 届 · 不同球员'],
  ['国际军团',5,ps=>ps.map(p=>facts(p).country).filter(c=>c&&c!=='USA'),'美国以外不同国家或地区'],
  ['冠军之路',3,ps=>ps.filter(p=>p[1]==='公牛'&&facts(p).champ.some(t=>t.year===1996)),'1995–96 公牛首发 · 不同球员'],
  ['GOAT 收藏家',5,ps=>ps.filter(p=>state.album[p[0]]>=98),'不同 GOAT 球员'],
  ['百年篮球',6,ps=>ps.map(p=>facts(p).year||facts(p).eras[0]).filter(Boolean).map(y=>Math.floor(y/10)),'不同年代 · 版本赛季或生涯首个年代']
 ];
 function progress(i,owned){
  const [name,target,select,label]=targets[i];
  const n=new Set(select(owned).map(v=>Array.isArray(v)?athleteKey(v):v)).size;
  return {name,target,n,label};
 }
 const known=()=>DB.filter(p=>state.album[p[0]]);
 function claim(i){
  if(!targets[i]||state.achievements['album'+i])return;
  const {target,n,name}=progress(i,known());
  if(n<target)return;
  state.achievements['album'+i]=true;state.badge=i;
  state.coins+=500;state.gems+=5;
  save();render();
  document.getElementById('albumStatus').textContent='已获得称号「'+name+'」与纪念徽卡 · 500 金币 + 5 钻石';
 }
 function render(){
  remember();
  const all=known(),total=new Set(DB.map(athleteKey)).size,got=new Set(all.map(athleteKey)).size;
  const fraction=(n,t)=>n+' / '+t+' · '+(100*n/t).toFixed(1)+'%';
  const select=(key,title,values)=>`<select aria-label="${title}" data-filter="${key}"><option value="">全部${title}</option>${values.map(v=>`<option ${String(v)===filters[key]?'selected':''}>${v}</option>`).join('')}</select>`;
  const drafts=[...new Set(DB.map(p=>facts(p).draft).filter(Boolean))].sort().reverse();
  document.getElementById('album').innerHTML=`<div class="section-head"><h2>历史图鉴</h2><span class="muted">永久点亮 · 出售后保留</span></div>
   <div class="panel"><b>独立球员　${fraction(got,total)}</b><br>卡片版本　${fraction(all.length,DB.length)}
   <details id="medals"><summary>收藏成就 · ${targets.filter((_,i)=>state.achievements['album'+i]).length}/7　每项 500 金币 + 5 钻石</summary>
   <div class="duos">${targets.map((_,i)=>{
    const {name,n,label,target}=progress(i,all),won=state.achievements['album'+i];
    return `<div class="pair ${won?'lit':''}"><strong>${won?'🏅 ':''}${name}</strong><p>${label} · ${n}/${target}</p>
     ${won?`<button class="secondary" data-equip="${i}">${state.badge===i?'正在展示 · 取下':'展示称号'}</button>`:`<button data-claim="${i}" ${n<target?'disabled':''}>领取</button>`}</div>`;
   }).join('')}</div></details>
   <div role="status" id="albumStatus"></div></div>
   <details class="panel" id="seasonCompare"><summary>像素赛季对比 · 首批 20 张</summary><div id="yearPair"></div></details>
   <div class="albumFilters">${select('club','球队',nbaClubs)}${select('era','年代',[2020,2010,2000,1990,1980,1970,1960,1950,1940])}
    ${select('rarity','初始品质',Object.keys(RANK))}${select('draft','选秀年份',drafts)}${select('award','荣誉',['冠军','MVP'])}${select('have','版本',['已获得','未获得'])}</div>
    <p class="muted">像素版本按当季记录筛选。其余卡按生涯和卡面球队筛选，冠军限历史征服代表首发。MVP 为常规赛。无可靠资料时不参与对应筛选。</p>
    <div id="albumPages" class="action-row"></div><div class="grid" id="albumCards"></div>`;
  const root=document.getElementById('album');
  Versions.compare(document.getElementById('yearPair'));
  root.onchange=e=>{if(e.target.dataset.filter){filters[e.target.dataset.filter]=e.target.value;page(0)}};
  root.onclick=e=>{
   if(e.target.dataset.equip!=null){
    const i=+e.target.dataset.equip;
    if(state.achievements['album'+i]){state.badge=state.badge===i?null:i;save();render();document.getElementById('medals').open=true}
   }
   if(e.target.dataset.claim!=null){claim(+e.target.dataset.claim);document.getElementById('medals').open=true}
   if(e.target.dataset.page!=null){page(+e.target.dataset.page);document.getElementById('albumPages').scrollIntoView()}
  };
  page(0);
 }
 function page(offset){
  const {club,era,rarity,draft,award,have}=filters;
  const cards=DB.filter(p=>{
   const f=facts(p);
   return (!club||club===p[1]||f.teams.includes(club))&&(!era||f.eras.includes(+era))&&
    (!rarity||rarityByOVR(p[3])===rarity)&&(!draft||f.draft===+draft)&&
    (!award||(award==='MVP'?f.mvp:f.champ.length))&&(!have||!!state.album[p[0]]===(have==='已获得'));
  });
  document.getElementById('albumPages').innerHTML=`<button data-page="${offset-1}" ${!offset?'disabled':''}>上一页</button> ${cards.length} 张 · ${offset+1}/${Math.ceil(cards.length/24)||1} <button data-page="${offset+1}" ${offset*24+24>=cards.length?'disabled':''}>下一页</button>`;
  document.getElementById('albumCards').innerHTML=cards.slice(offset*24,offset*24+24).map(p=>{
   const f=facts(p),lit=state.album[p[0]];
   return `<div class="albumItem ${lit?'owned':''}"><small>${lit?'★ 已获得':'◇ 未获得'} · ${f.draft?f.draft+' 届':'选秀未收录'} ${f.mvp?'MVP':''}${f.champ.length?' 🏆':''}</small>${cardHTML({id:p[0],data:p,rarity:rarityByOVR(p[3])})}</div>`;
  }).join('')||'<p>暂无对应版本</p>';
 }
 function badge(){
  return state.achievements['album'+state.badge]?targets[state.badge]?.[0]||'':'';
 }
 return {remember,render,claim,facts,badge};
})();
