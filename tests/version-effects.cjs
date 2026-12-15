// Replay identical possessions on both sides of a made-shot threshold.
const fs=require('node:fs'),assert=require('node:assert/strict');
const src=['data/seasons.js','matches/engine.js'].map(f=>fs.readFileSync(f,'utf8')).join('\n');
const {seasonCards,squad,newGame,playPossession}=Function(src+';return {seasonCards,squad,newGame,playPossession}')();
const lineup=Array.from({length:5},(_,i)=>['P'+i,90,90,90,90,90]);
const original=Math.random;
try{
 for(const v of seasonCards){
  const tactic=({run:3,drive:1,mid:4,post:1,deep:2})[v.trigger]||0;
  function resolve(enabled,roll){
   Math.random=()=>.5;
   const a=squad(lineup,tactic,0),b=squad(lineup,tactic,0),g=newGame(a,b);
   const player=v.trigger==='guard'?b.players[0]:a.players[v.trigger==='pass'?1:0];
   player.profile={...v.attributes,trait:v.trait,trigger:enabled?v.trigger:''};
   g.period=4;g.time=80;
   // Duration, shooter, passer, shot type, turnover, optional block, make.
   const sequence=[.36,.01,.01,v.trigger==='deep'?0:.999,.99];
   if(v.trigger!=='deep')sequence.push(.99);
   sequence.push(roll);
   Math.random=()=>sequence.shift()??.5;
   playPossession(g);
   assert.equal(g.log[0].text.includes(v.trait),enabled);
   return a.points;
  }
  let margin=0;
  for(let i=0;i<1000;i++){
   const roll=(i+.5)/1000;
   margin+=resolve(true,roll)-resolve(false,roll);
  }
  assert(v.trigger==='guard'?margin<0:margin>0,v.imageId);
 }
}finally{Math.random=original}
console.log('PASS 268 season traits changed results in the expected direction, 268,000 paired possessions');
