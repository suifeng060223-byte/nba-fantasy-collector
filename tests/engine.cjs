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
   const score=Number(performance(p,true).grade);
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
