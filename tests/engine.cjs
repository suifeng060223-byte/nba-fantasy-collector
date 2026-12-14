const fs=require('node:fs'), assert=require('node:assert/strict');
const src=['matches/data.js','features/chemistry.js','matches/engine.js','features/report.js'].map(f=>fs.readFileSync(f,'utf8')).join('\n');
eval(src+`
function simulate(effects,seed){
 Math.random=()=>((seed=seed*16807%2147483647)/2147483647);
 const g=newGame(classicSide(classicTeams[3],85),classicSide(classicTeams[1],85));
 g.teams[0].effects=effects;
 g.teams[0].tactic=seed%5;
 while(!g.done&&g.log.length<600)playPossession(g);
 assert(g.mvp&&g.period>=4);
 for(const side of g.teams){
  assert.equal(side.points,side.players.reduce((sum,p)=>sum+p.pts,0));
  for(const p of side.players){
   assert(p.pts===p.fg*2+p.trey&&p.trey<=p.tpa&&p.fg<=p.fga&&p.clutch<=p.pts);
   const score=Number(gradePerformance(p,true).grade);
   assert(score>=1&&score<=10);
  }
 }
 return g.teams.map(t=>t.points).join('-');
}
const normal=Array.from({length:50},(_,i)=>simulate({},i+1));
for(const g of pairings){
 const boosted=normal.map((_,i)=>simulate(g.effects,i+1));
 assert.notDeepEqual(boosted,normal,g.title);
}
console.log('PASS 650 games, all 12 pairings affect play');
`);
eval(src+`
for(const [advantage,opponent] of [[1,4],[2,1],[3,2],[4,3]]){
 assert(matchup(advantage,opponent)>0&&matchup(opponent,advantage)<0);
}
assert.equal(matchup(0,4),0);
assert.equal(weekIds(weekNumberAtRotation).join(','),'8,9,10');
assert.equal(new Set(Array.from({length:11},(_,i)=>weekIds(weekNumberAtRotation+i)).flat()).size,11);
assert(classicTeams.every(t=>t.five.length===5&&historyNotes[t.year]));
console.log('PASS: tactic counters, rotation and 12 historical summaries');
`);

eval(src+`
for(const [i,t] of classicTeams.entries()){
 const def=classicSide(t,historyLevel(i)).tactic;
 assert(scouts[t.year][1]&&def===scouts[t.year][0]&&def>0);
 assert(historyLevel(i)>77+2*i&&(!i||historyLevel(i)>historyLevel(i-1)));
 assert(matchup(counters.indexOf(def),def)*.006<=.02);
}
const home=classicSide(classicTeams[10],87),away=classicSide(classicTeams[10],90);
home.tactic=3;
const g=newGame(home,away);
while(!g.done)playPossession(g);
assert(home.favorable===home.attackCount&&away.favorable===0&&away.tipped===0);
assert.equal(home.tipped,g.log.filter(e=>e.text.includes('战术克制')).length);
console.log('PASS 12 scouting reports, matchup cap and real shot tracking');
`);
eval(fs.readFileSync('matches/career.js','utf8')+`
const state={},prizes=[];
const pay=(name,c,d)=>prizes.push([name,c,d]);
Career.record(state,{win:true,assists:80,upset:true},pay);
assert.equal(prizes.length,5);
assert(Career.valid(state.career));
for(let i=2;i<=300;i++)Career.record(state,{win:false},pay);
const played=prizes.filter(([name])=>name.startsWith('累计出赛'));
assert.equal(played.length,17);
assert.equal(new Set(played.map(p=>p[0])).size,17);
assert(played.every((p,i)=>!i||i>=15&&p[1]===played[14][1]||
 (p[1]>played[i-1][1]&&p[2]>played[i-1][2])));
assert.equal(state.career.played,300);
console.log('PASS career 300 games, multi-tier stacking, repeat thresholds and payout cap');
`);
