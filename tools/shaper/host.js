// Shaper edition only. Values in data attributes are arguments, never executable code.
const ShaperGame=(()=>{
 const click={
  switchTab,renderCollection,claimTask,buyMarket,trainPlayer,sellMarketPlayer,
  collectionPage:p=>collectionPage(Number(p)),changeSalePage:p=>changeSalePage(Number(p)),
  pull:kind=>pull(kind==='ten'?10:1,kind),
  card:(name,uid)=>showPlayerDetail(name,uid),
  lineup:()=>Posters.lineup(),dismiss:()=>document.getElementById('posterDialog').close(),
  backup:()=>document.getElementById('backup').click(),
  starterGift,firstGame,recommend,claimAll,manualMarketRefresh,selectAllDuplicates,
  sellSelectedPlayers,clearSellSelection,dailyCheckin,exchangeSelected,clearExchangeSelection,
  playArena,refreshOpponent,toggleLite,exportSave,resetGame,closeDetail,skipDoorReveal,closeReveal
 };
 const change={
  renderArena,renderMarketSell,
  setLineup:(pos,_,node)=>setLineup(pos,node.value),
  filter:(key,field,node)=>setPlayerViewFilter(key,field,node.value),
  exchange:(_,__,node)=>toggleExchangeCard(node.value,node.checked),
  sell:(uid,_,node)=>toggleSellSelection(uid,node.checked)
 };
 for(const [type,handlers] of Object.entries({click,change})){
  document.addEventListener(type,event=>{
   const node=event.target.closest('[data-fc-'+type+']');
   if(!node||node.disabled)return;
   const action=node.getAttribute('data-fc-'+type);
   if(Object.prototype.hasOwnProperty.call(handlers,action))handlers[action](node.dataset.arg,node.dataset.field,node);
  });
 }
 const byId=id=>document.getElementById(id);
 const bindings=JSON.parse(byId('host-api').textContent);
 const names=byId('teamName');
 const note=byId('nameStatus');
 const clear=byId('clearTeamName');
 clear.onclick=()=>{
  names.value='';state.teamName='';persist();
  note.textContent='已使用默认队名。';
 };
 async function approvedName(requested){
  if(!requested)return '我的梦幻首发';
  if(bindings.teamName!=='window.ColorboxAI.security.checkAudit'||!window.ColorboxAI?.security?.checkAudit)throw Error('请在虎扑内验证队名，或清空队名后重试。');
  let timer;
  try{
   const deadline=new Promise((_,reject)=>{
    timer=setTimeout(()=>reject(Error('队名检测超时，可重试或清空队名。')),8000);
   });
   const result=await Promise.race([window.ColorboxAI.security.checkAudit({content:requested}),deadline]);
   if(result?.code===401)throw Error('请登录虎扑后重试，或清空队名使用默认名称。');
   if(result?.code!==200)throw Error('队名检测暂不可用，请稍后重试或清空队名。');
   if(result.data!==true)throw Error('队名未通过检测，请修改或清空后重试。');
   return requested;
  }finally{clearTimeout(timer)}
 }
 function safeTop(){
  if(bindings.header!=='window.ColorboxAI.getFullscreenSafeTop()'||!window.ColorboxAI?.getFullscreenSafeTop)return;
  try{
   const offset=window.ColorboxAI.getFullscreenSafeTop();
   if(Number.isFinite(offset)&&offset>=0){
    document.documentElement.style.setProperty('--host-top',offset+'px');
    updateHeaderInset();
   }
  }catch{/* The CSS safe area still applies outside the host. */}
 }
 let revision=0,reported=false;
 async function ready(){
  const check=++revision;
  try{
   await rosterReady;
   await document.fonts?.ready;
   const important=[...document.images].filter(el=>{
    const r=el.getBoundingClientRect();
    return r.width&&r.height&&r.bottom>0&&r.top<innerHeight;
   });
   await Promise.all(important.map(img=>img.decode()));
   await new Promise(resolve=>requestAnimationFrame(resolve));
   if(check!==revision||reported||document.hidden||saveBlocked)return;
   if(!photoCatalogReady||DB.length!==packaged.rosterCount||
      (packaged.pixelOnly?!seasonCards.length || seasonCards.some(v=>!v.imageId):!localPhotos.size)||localPhotos.size!==packaged.players.length||
      !byId('recent').childElementCount||!document.querySelector('.view.active')||
      !document.querySelector('button[data-tab="matches"]')||
      (state.guide==='start'&&!byId('guideNext'))||typeof Matches==='undefined'||
      typeof Posters==='undefined'||typeof Album==='undefined'||typeof Career==='undefined')return;
   if(typeof window.ShaperPerformance?.markReady==='function'){
    window.ShaperPerformance.markReady();
    reported=true;
   }
  }catch{/* Never report a failed bootstrap as ready. */}
 }
 window.addEventListener('shaper:performance:reset',()=>{reported=false;safeTop();ready()});
 window.addEventListener('pageshow',event=>{if(event.persisted||!reported)ready()});
 document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!reported)ready()});
 safeTop();
 ready();
 return {approvedName};
})();
