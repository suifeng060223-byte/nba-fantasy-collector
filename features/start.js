// Five-position assignment. Process each athlete once, even with multiple editions.
function bestFive(cards){
 const people=new Map();
 for(const c of cards){
  const id=athleteKey(c.data);
  if(!people.has(id))people.set(id,[]);
  people.get(id).push(c);
 }
 const dp=new Map([[0,{score:0,slots:{}}]]);
 for(const versions of people.values()){
  const previous=[...dp];
  for(const c of versions){
   const rating=getOVR(c);
   for(const pos of eligiblePositions(c.data)){
    const bit=1<<POS.indexOf(pos);
    for(const [mask,item] of previous){
     if(mask&bit)continue;
     const score=item.score+rating*10+Number(c.data[2]===pos);
     if((dp.get(mask|bit)?.score??-1)<score)
      dp.set(mask|bit,{score,slots:{...item.slots,[pos]:c.uid}});
    }
   }
  }
 }
 return dp.get(31)?.slots;
}
function recommend(){
 const lineup=bestFive(ownedPlayers());
 if(!lineup)return alert('目前无法组成五个合法位置，请先补充球员。');
 state.lineup=lineup;
 if(state.guide==='roster')state.guide='game';
 save();
 document.getElementById('lineupNotice').textContent='已按总评分推荐首发，同分优先主位置。';
 showGuide();
}
function firstGame(){
 if(lineupMetrics().chosen.length!==5)return alert('请先组成五人首发。');
 state.guide='done';save();showGuide();
 switchTab('matches');
 const button=document.querySelector('#matches [data-op="history"]');
 if(button){
  button.click();
  document.querySelector('#matches [data-op="go:0"]').click();
 }
}
function starterGift(){
 if(saveBlocked||state.giftClaimed)return;
 try{
  if(JSON.parse(localStorage.getItem(SAVE_KEY)||'{}').giftClaimed)return location.reload();
 }catch(error){if(error.name!=='SecurityError')return}
 const used=new Set(),cards=[];
 // This pack never calls rarityRoll or increments paid pull counters.
 function draw(filter){
  const pool=DB.slice(0,500).filter(p=>!used.has(athleteKey(p))&&filter(p));
  const p=pool[Math.floor(Math.random()*pool.length)];
  used.add(athleteKey(p));
  cards.push({id:p[0],uid:Date.now()+cards.length+Math.random(),acquired:Date.now(),gift:true,rarity:rarityByOVR(p[3])});
 }
 draw(p=>p[3]>=90&&p[3]<=94);
 for(const pos of POS)draw(p=>p[2]===pos&&p[3]<90);
 while(cards.length<10)draw(p=>p[3]<90);
 cards.forEach(addPlayer);
 state.giftClaimed=true;state.guide='roster';
 save();showGuide();
 document.getElementById('tipoff').scrollIntoView();
}
function showGuide(){
 const box=document.getElementById('tipoff');
 if((state.guide==='done'&&state.giftClaimed)||saveBlocked){box.replaceChildren();return}
 if(!state.guide||state.guide==='done'){
  box.innerHTML=state.giftClaimed?'':'<button class="secondary" onclick="starterGift()">领取一次性新手十连</button>';
  return;
 }
 const step=state.guide==='roster'?1:state.guide==='game'?2:0;
 const cards=ownedPlayers().filter(x=>x.gift).sort((a,b)=>getOVR(b)-getOVR(a));
 const title=['领取你的首支球队','十连已到账 · 选出最强五人','首发就位 · 迎战绿军'][step];
 const text=['免费获得 10 名不同球员，含一张传奇。独立礼包，不影响常规招募概率。','根据主位和备选位置自动组队，之后可在梦幻阵容调整。','进入历史征服，选择快速模拟即可完成第一场。'][step];
 box.innerHTML=`<div class="panel rookie"><div class="eyebrow">TIP-OFF　0${step+1} / 03</div><h2>${title}</h2><p>${text}</p>
 ${cards.length?`<div class="giftStrip">${cards.filter(c=>step===1||Object.values(state.lineup).includes(c.uid)).map(c=>`<div>${portraitHTML(c.data,c.rarity)}<b>${getOVR(c)} · ${c.rarity}</b><small>${c.data[6]}</small></div>`).join('')}</div>`:''}
 <div class="action-row"><button id="guideNext">${['免费领取十连','一键推荐首发','开始首战'][step]}</button><button class="secondary" id="skipGuide">跳过引导</button></div></div>`;
 document.getElementById('guideNext').onclick=[starterGift,recommend,firstGame][step];
 document.getElementById('skipGuide').onclick=()=>{state.guide='done';save();showGuide()};
}
showGuide();

// Accept old raw exports as well as mode-tagged saves. Reject unsafe DOM values.
function restoreData(data){
 const valid=n=>Number.isSafeInteger(n)&&n>=0;
 const record=v=>v&&typeof v==='object'&&!Array.isArray(v);
 if(!record(data)||!Array.isArray(data.owned)||![data.coins,data.gems,data.pulls].every(valid))throw Error('存档结构不完整');
 if(!isStandardSave(data))throw Error('仅支持正式存档，不能导入其他版本的特殊存档');
 const ids=new Set();
 for(const c of data.owned){
  if(!record(c)||!player(c.id)||!/^\d+(\.\d+)?$/.test(String(c.uid))||ids.has(String(c.uid))||!valid(c.level??0)||(c.level??0)>5)
   throw Error('卡牌编号或等级异常，请确认球员名单已载入');
  // A backup may contain cached display fields. Only the bundled roster supplies card text.
  delete c.data;
  normalizeCard(c);
  ids.add(String(c.uid));
 }
 const value=standardSave(data);
 if(value.teamName!==undefined&&typeof value.teamName!=='string')throw Error('队名格式错误');
 if(value.matches?.squads&&Object.values(value.matches.squads).some(slots=>!record(slots)))throw Error('挑战阵容格式错误');
 if(![value.lineup,value.tasks,value.achievements].every(record)||!Array.isArray(value.exchangeSelection))throw Error('阵容或任务格式错误');
 if(!Array.isArray(value.market)||value.market.some(c=>!player(c.id)||!valid(c.price)||!/^\w+$/.test(c.slot)||c.rarity!==rarityByOVR(player(c.id)[3])))throw Error('市场数据异常');
 if(value.album&&(!record(value.album)||Object.values(value.album).some(n=>!valid(n)||n>99)))throw Error('历史图鉴数据异常');
 if(value.clubBest!==undefined&&(!record(value.clubBest)||!valid(value.clubBest.cards)||!valid(value.clubBest.legends)||
  value.clubBest.legends>value.clubBest.cards))throw Error('收藏成就格式错误');
 if(value.career!==undefined&&!Career.valid(value.career))throw Error('生涯记录异常');
 if(value.matches){
  if(value.matches.ballot&&(!Array.isArray(value.matches.ballot)||value.matches.ballot.some(x=>!Array.isArray(x)||typeof x[0]!=="string"||!valid(x[1])||x[1]>10)))throw Error("评分记录异常");
  const m=value.matches;
  if(m.skills&&(!record(m.skills)||typeof m.skills.day!=='string'||!Array.isArray(m.skills.claimed)||
   m.skills.claimed.some(k=>!['pass','three','coach'].includes(k))))throw Error('技术挑战记录异常');
  if(!Array.isArray(m.stars)||m.stars.length>12||m.stars.some(n=>n!=null&&(!valid(n)||n>3))||!record(m.wins)||!record(m.squads)||
    (m.daily&&!([0,1,2,3].includes(m.daily.count)))||(m.bonuses&&!record(m.bonuses)))throw Error('比赛记录异常');
 }
 value.giftClaimed=!!(state.giftClaimed||value.giftClaimed||value.owned.some(c=>c.gift));
 value.guide='done';
 return value;
}
document.getElementById('backup').onchange=async e=>{
 const file=e.target.files[0];e.target.value='';
 if(!file)return;
 try{
  const data=restoreData(JSON.parse(await file.text()));
  if(!confirm('导入 '+data.owned.length+' 张卡牌，将覆盖本地进度。确定已备份并继续？'))return;
  localStorage.setItem(SAVE_KEY,JSON.stringify(data));
  location.reload();
 }catch(err){alert('导入失败，原存档未修改。'+err.message)}
};
