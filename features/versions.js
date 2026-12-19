// The original save's id is the immutable cardId. Display labels never serve as keys.
const Versions=(()=>{
 const catalog=new Map(seasonCards.map(v=>[v.cardId,v]));
 const labels=new Map();
 const effects={
  run:'反击或抢断后的两分进攻 +4',drive:'快攻或强攻时突破终结 +4',
  pass:'传球创造机会，队友投篮能力 +3',mid:'压低节奏时中距离 +4',
  clutch:'末节或加时最后两分钟分差 ≤5 时投篮 +5',
  post:'强攻内线时低位终结 +5',deep:'外线战术下三分 +4',
  cut:'接到组织 ≥85 的队友传球后投篮 +3',guard:'对位时防守两分出手 +4'
 };
 function register(p){
  const cardId=p[0],v=catalog.get(cardId);
  p.cardId=cardId;
  p.playerId=athleteKey(p);
  p.imageId=v?.imageId||null;
  if(v){
   if(p.playerId!==v.playerId)throw Error('球员与赛季记录不匹配');
   p[1]=v.team;p[2]=v.positions[0];p[7]=v.season;p[8]=v.positions.slice(1);p[9]=v.year;
   matchEditions[cardId]=[v.year,v.age];
  }else if(/^2K\d+$/.test(p[7])){
   const year=matchEditions[cardId]?.[0];
   const serial=String(DB.indexOf(p)+1).padStart(3,'0');
   p[7]=year?seasonLabel(year):'赛季待核 · '+serial;
  }
  if(v||/ · 2K\d+$/.test(cardId))labels.set(cardId,p[6]+' · '+p[7]);
 }
 function art(cardId){
  const v=catalog.get(cardId);
  return v&&{url:'images/pixel/'+v.imageId+'.png',action:true,pixel:true,credit:'AI 像素插画',context:v.trait};
 }
 const axes={finish:'终结',shot:'投射',pass:'组织',def:'防守',strength:'力量',speed:'速度',boards:'篮板',three:'三分'};
 function ratings(v,lv=0){
  return Object.fromEntries(Object.entries(v.attributes).map(([k,n])=>[k,Math.min(99,n+lv)]));
 }
 function stats(v,lv=0){
  const a=ratings(v,lv);
  return Object.entries(axes).map(([k,label])=>'<div class="detail-stat"><span class="muted">'+label+'</span><b>'+a[k]+'</b></div>').join('');
 }
 function detail(v,lv){
  const box=document.querySelector('#detailContent .detail-stats'),p=v.perGame;
  box.innerHTML=stats(v,lv);
  const panel=document.createElement('div');
  panel.className='yearData';
  panel.innerHTML='<strong>'+v.trait+' · '+effects[v.trigger]+'</strong><p>'+v.team+' #'+v.number+' · '+v.age+' 岁 · '+v.games+' 场常规赛</p>'+
    '<p>场均 '+p.pts+' 分 / '+p.trb+' 板 / '+p.ast+' 助 / '+(p.stl??'未记录')+' 抢断 / '+(p.blk??'未记录')+' 盖帽 / '+(p.tov??'未记录')+' 失误</p>'+
    '<p>当季荣誉 · '+(v.honors.join(' · ')||'暂无收录')+'</p><small>'+v.source+'<br>'+v.verification+'<br>AI 像素插画 · '+v.imageId+'</small>';
  box.nextElementSibling.replaceWith(panel);
 }
 const groups=new Map();
 seasonCards.forEach((card,i)=>{
  if(!groups.has(card.playerId))groups.set(card.playerId,[]);
  groups.get(card.playerId).push(i);
 });
 function compare(root,start=0){
  const active=seasonCards[start];
  const indices=groups.get(active.playerId);
  const second=indices[(indices.indexOf(start)+1)%indices.length];
  const values=second===start?[active]:[active,seasonCards[second]];
  root.innerHTML=`<div class="section-head"><h2>赛季卡对比</h2><span class="muted">${groups.size} 人 · ${seasonCards.length} 版</span></div>
  <div class="action-row"><select aria-label="选择球员" id="yearPlayer">${[...groups.values()].map(([i])=>`<option value="${i}" ${indices[0]===i?'selected':''}>${seasonCards[i].name}</option>`).join('')}</select>
  ${indices.map(i=>`<button data-year-pair="${i}" class="${start===i?'':'secondary'}">${seasonCards[i].season}</button>`).join('')}</div>
  <p class="muted">点击卡片查看当季数据与荣誉。下方为初始游戏估值，金色数字表示该项更高。</p>
  <div class="yearCards">${values.map(v=>`<div>${cardHTML({id:v.cardId,data:player(v.cardId),rarity:rarityByOVR(player(v.cardId)[3])})}<p>${v.team} #${v.number} · ${v.age} 岁<br>${v.positions.join(' / ')}</p><strong>${v.trait}</strong><p>${effects[v.trigger]}</p></div>`).join('')}</div>
  <div class="yearBars">${Object.entries(axes).map(([key,label])=>{
   const [a,b]=values.map(v=>v.attributes[key]);
   if(b===undefined)return `<div><b>${a}</b><meter min="0" max="100" value="${a}"></meter>${label}</div>`;
   return `<div><b class="${a>b?'stronger':''}">${a}</b><meter min="0" max="100" value="${a}"></meter>${label}<meter min="0" max="100" value="${b}"></meter><b class="${b>a?'stronger':''}">${b}</b></div>`;
  }).join('')}</div>`;
  root.querySelector('#yearPlayer').onchange=e=>compare(root,Number(e.target.value));
  root.onclick=e=>{const key=e.target.dataset.yearPair;if(key!=null)compare(root,+key)};
 }
 return {register,lookup:id=>catalog.get(id),label:id=>labels.get(id)||id,art,detail,compare,ratings};
})();
function cardLabel(id){return Versions.label(id)}
document.getElementById('openSeasons').addEventListener('click',()=>{
 switchTab('album');
 const box=document.getElementById('seasonCompare');
 box.open=true;
 box.scrollIntoView({block:'start'});
});
