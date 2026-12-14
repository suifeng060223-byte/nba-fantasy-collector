// Reproducible win rates. Run with node tests/balance.cjs [games-per-pair].
const fs=require('node:fs');
const source=['matches/data.js','matches/engine.js'].map(f=>fs.readFileSync(f,'utf8')).join('\n');
const games=Number(process.argv[2]||240);
eval(source+`
function run(i,level,opponent,off,def){
 let wins=0;
 for(let k=1;k<=games;k++){
  let s=(982451653+k*7919+i*104729)%2147483647;
  Math.random=()=>((s=s*16807%2147483647)/2147483647);
  const team=classicTeams[i];
  const a=classicSide(team,level),b=classicSide(team,opponent);
  a.tactic=off;
  if(def!==undefined)b.tactic=def;
  const g=newGame(a,b);
  while(!g.done)playPossession(g);
  wins+=Number(a.points>b.points);
 }
 return wins;
}
const matrix=[];
for(let off=0;off<5;off++){
 const row=[];
 for(let def=0;def<5;def++)row.push(run(10,87,90,off,def));
 matrix.push(row);
}
function pct(w,n=games){return Math.round(w*1000/n)/10}
console.log('3-point underdog, matched 2017 rosters. Rows: user, columns: opponent. N='+games);
console.table(matrix.map(row=>row.map(v=>pct(v))));
for(const label of ['counter','balanced','countered']){
 let wins=0;
 for(let def=1;def<=4;def++){
  const off=label==='balanced'?0:label==='counter'?counters.indexOf(def):counters[def];
  wins+=matrix[off][def];
 }
 console.log(label,wins,4*games,pct(wins,4*games));
}
const levels=classicTeams.map((_,i)=>typeof historyLevel==='function'?historyLevel(i):77+2*i);
const record=levels.map((level,i)=>run(i,90,level,0));
console.log('90-strength mirror roster vs each stage',levels,record.map(x=>pct(x)),pct(record.reduce((a,b)=>a+b),games*12));
`);
