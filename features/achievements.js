// Preserve the original five keys. One claim collects every newly reached tier.
const ClubGoals=(()=>{
 const goals=[
  ['collector','球员卡持有峰值',()=>state.clubBest.cards,[
   [5,120,0,'初露锋芒'],[20,350,0,'收藏达人'],[50,500,5],[100,800,8],[250,1200,12],[500,1800,18],[1000,2600,26]]],
  ['pull','累计招募',()=>state.pulls,[
   [30,250,0,'卡包爱好者'],[60,450,4],[100,700,7],[200,1100,11],[500,1800,18],[1000,2600,26]]],
  ['legend','传奇及以上持有峰值',()=>state.clubBest.legends,[
   [1,500,0,'传奇降临'],[5,650,6],[10,850,8],[25,1200,12],[50,1600,16],[100,2200,22]]],
  ['arena','竞技场累计胜场',()=>state.arenaWins||0,[
   [5,300,0,'竞技新星'],[10,500,5],[20,800,8],[40,1150,11],[75,1600,16],[100,2100,21]]]
 ];
 function remember(){
  const prior=state.clubBest;
  state.clubBest={
   cards:Math.max(prior?.cards||0,state.owned.length),
   legends:Math.max(prior?.legends||0,state.owned.filter(c=>RANK[c.rarity]>=4).length)
  };
 }
 function progress([id,label,read,tiers]){
  const value=read();
  const open=tiers.filter(([n])=>!state.achievements[id+n]);
  const due=open.filter(([n])=>value>=n);
  const [target,c,d,title]=open[0]||tiers[tiers.length-1];
  const coins=due.reduce((sum,t)=>sum+t[1],0),gems=due.reduce((sum,t)=>sum+t[2],0);
  return {id,label,value,target,title:title||tiers[0][3],done:!open.length,due,coins,gems,
   detail:due.length?Career.amount(coins,gems):Career.amount(c,d)};
 }
 function render(){
  remember();
  document.getElementById('achievementList').innerHTML=goals.map(goal=>{
   const g=progress(goal);
   return `<div class="achievement"><b>🏅 ${g.title}</b><p class="muted">${g.label} · ${g.value} / ${g.target}</p>
    <div class="progress"><span style="width:${Math.min(100,g.value/g.target*100)}%"></span></div>
    <div class="action-row"><small>${g.done?'全部完成':g.detail}</small>
     <button data-club-goal="${g.id}" ${g.due.length?'':'disabled'}>${g.done?'已领取':g.due.length?'领取 '+g.due.length+' 档':'未完成'}</button></div></div>`;
  }).join('');
 }
 document.getElementById('achievementList').onclick=e=>{
  const goal=goals.find(g=>g[0]===e.target.dataset.clubGoal);
  if(!goal)return;
  const {id,label,due,coins,gems}=progress(goal);
  if(!due.length)return;
  for(const [n] of due)state.achievements[id+n]=true;
  state.coins+=coins;state.gems+=gems;
  save();
  document.getElementById('clubPayout').textContent=label+' · 已领 '+due.length+' 档，+'+Career.amount(coins,gems);
 };
 remember();
 return {remember,render};
})();
