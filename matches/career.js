// Counters are the claim record. Payouts and the new totals are saved together.
const Career=(()=>{
 const tracks=[
  ['played','累计出赛','场',[1,3,5,10,20,35,50,75,100],25],
  ['wins','累计胜利','胜',[1,3,5,10,20,30,50,75,100],25],
  ['assists','团队助攻','次',[25,75,150,300,600,1000,1500,2250,3000],750],
  ['upsets','以弱胜强','胜',[1,3,5,10,15,20,30,40,50],10]
 ];
 const amount=(coins,gems)=>coins+' 金币'+(gems?' · '+gems+' 钻石':'');
 function next(track,n){
  const [key,,,targets,step]=track;
  const last=targets[targets.length-1];
  const tier=n<last?targets.findIndex(t=>t>n):targets.length+Math.floor((n-last)/step);
  const target=targets[tier]??last+step*(1+tier-targets.length);
  const rank=Math.min(tier,14);
  return {target,coins:150+rank*100+(key==='upsets'?150:0),gems:2+rank};
 }
 function record(state,{win,assists=0,upset=false},add){
  const counts=state.career??={};
  const gains={played:1,wins:+win,assists,upsets:+(win&&upset)};
  for(const track of tracks){
   const [key,label,unit]=track;
   const old=counts[key]||0,total=old+gains[key];
   counts[key]=total;
   for(let reward=next(track,old);reward.target<=total;reward=next(track,reward.target)){
    add(label+' · '+reward.target+unit,reward.coins,reward.gems);
   }
  }
 }
 function upcoming(state){
  const played=state.career?.played||0;
  const goal=next(tracks[0],played);
  return '已出赛 '+played+' 场 · 再打 '+(goal.target-played)+' 场得 '+amount(goal.coins,goal.gems);
 }
 function board(state){
  return `<div class="careerGrid">${tracks.map(track=>{
   const [key,label,unit]=track,n=state.career?.[key]||0,goal=next(track,n);
   return `<div><b>${label}</b><span>${n} / ${goal.target} ${unit}</span>
    <progress value="${n}" max="${goal.target}" aria-label="${label}"></progress>
    <small>下一档 +${amount(goal.coins,goal.gems)}</small></div>`;
  }).join('')}</div><small class="muted">从 V4.6 起累计，跨档奖励叠加到账。第 15 档起奖励金额封顶，仍可持续升级。竞技场计出赛、胜场和逆袭，助攻仅计比赛中心。</small>`;
 }
 function valid(c){
  return c&&tracks.every(([key])=>Number.isSafeInteger(c[key])&&c[key]>=0&&c[key]<1e12)
   &&c.upsets<=c.wins&&c.wins<=c.played;
 }
 return {record,upcoming,board,valid,amount};
})();
