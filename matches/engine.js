// A possession advances both clocks. Live and instant playback use the same steps.
const tactics=['均衡进攻','内线强攻','外线三分','防守反击','压低节奏'];
// Small matchup edge. Balance has no fixed counter.
const counters=[-1,4,1,2,3];
const tacticNotes=['按各位置能力分配球权','主攻内线，克制压低节奏','增加三分，拉开内线防守','施压抢断，克制外线三分，体力消耗较快','减少失误和回合数，限制防守反击'];
function matchup(off,def){
 return counters[off]===def?3.3:counters[def]===off?-3.3:0;
}
// Season-specific game plans used by both the scouting panel and the simulation.
const scouts={
 1986:[1,'伯德在高位分球，麦克海尔和帕里什轮流要位。拉开空间，迫使双塔离开篮下。'],
 1987:[3,'魔术师拿到篮板就找沃西快下。少打冒险传球，别给湖人连续起速的机会。'],
 1989:[4,'托马斯控制节奏，杜马斯消耗外线持球人。尽早落低位，别让每次进攻拖到最后。'],
 1996:[3,'乔丹和皮蓬联手压迫持球人，断球后直冲篮筐。落好阵地再出球。'],
 1999:[1,'邓肯和罗宾逊守住禁区，进攻从低位发起。用外线投射调动双塔。'],
 2001:[1,'奥尼尔深位接球，科比惩罚夹击。进攻时把大个子拉出禁区，寻找空位三分。'],
 2004:[4,'比卢普斯稳住半场节奏，华莱士组合保护禁区。提前卡位，争取二次进攻。'],
 2008:[3,'加内特协防，隆多抢断后迅速推进。稳住球权，让对手多打半场进攻。'],
 2013:[3,'詹姆斯和韦德夹击后直奔前场。减少横传，拖慢回合，保护退防。'],
 2014:[2,'帕克突分带动连续转移，侧翼在底角等球。压迫第一传，争取直接反击。'],
 2017:[2,'库里和汤普森绕掩护接球，杜兰特能在弱侧终结。提前干扰传球，提速反击。'],
 2023:[1,'约基奇在肘区策应，穆雷绕掩护，戈登空切。拉开空间，用三分回应内线得分。']
};
function historyLevel(i){return [85,87,88,89,90,91,93,94,96,98,100,102][i]}
function tacticalHint(chosen,opponent){
 const edge=matchup(chosen,opponent);
 return (edge>0?'对位有利':edge<0?'对位不利':'常规对位')+' · '+tacticNotes[chosen];
}
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
function pick(list,weight){
 const weights=list.map(weight);
 let ticket=Math.random()*weights.reduce((a,b)=>a+b,0);
 return list.find((_,i)=>(ticket-=weights[i])<0)||list[0];
}
function squad(roster,tactic,chem){
 const players=roster.map(([name,score,boards,pass,def,three],i)=>({
  name,score,boards,pass,def,three,i,energy:100,form:Math.round(Math.random()*6-3),
  clutch:0,pts:0,reb:0,ast:0,stl:0,blk:0,to:0,fg:0,fga:0,trey:0,tpa:0
 }));
 return {players,tactic,chem,points:0,attackCount:0,favorable:0,tipped:0};
}
function classicRoster(team,level){
 return team.five.map(([name,...stats])=>[name,...stats.map(x=>level+x-6)]);
}
function classicSide(team,level){
 return squad(classicRoster(team,level),scouts[team.year][0],3);
}
function newGame(home,away){
 return {teams:[home,away],period:1,time:720,ball:0,log:[],done:false};
}
function clockText(g){
 return (g.period>4?'加时 '+(g.period-4):'第 '+g.period+' 节')+' · '+[Math.floor(g.time/60),g.time%60].map(n=>String(n).padStart(2,'0')).join(':');
}
// Situational ratings use the card's season, never the player's career maximum.
function seasonEdge(shooter,passer,marker,t,three,transition,clutch){
 const a=shooter.profile,b=passer.profile,d=marker.profile;
 const run=t===3||transition;
 let value=0;
 if(a&&!three){
  // Keep the position boost and level already applied by prepare().
  const finish=run||t===1;
  const target=finish?a.finish:t===4?a.shot:.55*a.finish+.45*a.shot;
  value+=target-Math.round(.55*a.finish+.45*a.shot);
  if(run)value+=(a.speed-85)*.18;
  if(t===1)value+=(a.strength-85)*.18;
 }
 if(d&&!three)value-=((run?d.speed:t===1?d.strength:85)-85)*.12;
 const triggers={
  run:run&&!three?4:0,drive:(run||t===1)&&!three?4:0,
  mid:t===4&&!three?4:0,post:t===1&&!three?5:0,
  clutch:clutch?5:0,deep:t===2&&three?4:0,cut:passer.pass>=85?3:0
 };
 const bonus=triggers[a?.trigger]||0;
 const assist=b?.trigger==='pass'?3:0, guard=d?.trigger==='guard'&&!three?4:0;
 const active=[bonus&&a,assist&&b,guard&&d].filter(Boolean);
 return {value:value+Math.min(6,bonus+assist)-guard,traits:active.map(p=>p.trait)};
}
function playPossession(g){
 if(g.done)return;
 const side=g.ball,off=g.teams[side],opp=g.teams[1-side];
 const t=off.tactic,fast=t===3,slow=t===4;
 const duration=Math.round(11+Math.random()*8+(slow?5:fast?-4:0));
 g.time=Math.max(0,g.time-duration);
 const attack=off.players,defense=opp.players;
 const shooter=pick(attack,p=>(p.score-48)*(t===1&&p.i>=3||t===2&&p.i<3?2.5:1)*(p.energy+80));
 const marker=defense[shooter.i];
 const passer=pick(attack.filter(p=>p!==shooter),p=>(p.pass-45)*(p.i===0?2.3:1));
 const range=shooter.profile?clamp((shooter.profile.three-48)/40,.025,1.15):1;
 const shot3=Math.random() < [0.33,0.1,0.68,0.29,0.24][t]*(shooter.i===4?0.42:1)*range;
 const fx=off.effects||{},defenseFx=opp.effects||{};
 const clutch=g.period>=4&&g.time<=120&&Math.abs(off.points-opp.points)<=5;
 const big=shooter.i>=3;
 const screen=big&&passer.i===0&&!shot3;
 const extra=(shot3?fx.three:fx.score)||0;
 const situational=(clutch?fx.clutch||0:0)+(fast||g.breakaway?fx.break||0:0)
   +(shot3?fx.cut||0:big?fx.inside||0:fx.drive||0)
   +(screen?(fx.pick||0)+(fx.lob||0):0);
 const season=seasonEdge(shooter,passer,marker,t,shot3,g.breakaway,clutch);
 const skill=(shot3?shooter.three:shooter.score)+Math.min(4,extra+situational)+season.value;
 const advantage=matchup(t,opp.tactic);
 off.attackCount++;
 if(advantage>0)off.favorable++;
 const edge=skill+shooter.form-marker.form+advantage-marker.def-(defenseFx.def||0)+off.chem-opp.chem+(shooter.energy-marker.energy)*0.13;
 const stop=opp.tactic===3;
 let event;
 g.ball=1-side;
 if(Math.random()<clamp(.12+(marker.def+(defenseFx.def||0)-passer.pass-(fx.steady||0))*.002+(stop?.031:0)+(slow?-.012:fast?.011:0),.04,.25)){
  shooter.to++;
  const steal=Math.random()<.65;
  if(steal)marker.stl++;
  event=shooter.name+' 失误'+(steal?'，'+marker.name+' 抢断':'，球出界');
  g.breakaway=steal;
 }else{
  shooter.fga++;
  if(shot3)shooter.tpa++;
  const block=!shot3 && Math.random()<clamp(.032+(marker.i>=3?.03:0)+(marker.def-skill)*.001,.01,.13);
  const chance=(shot3?.368:.585)+edge*.006+(stop?.006:0)+(fast&&g.breakaway?.15:0)
   +(slow?.002:0)+(t===1&&shooter.i>=3?.041:0)-(100-shooter.energy)*.0009;
  g.breakaway=false;
  const move=screen&&fx.lob?'空接':screen&&fx.pick?'挡拆顺下':shot3?'外线出手':t===1?'背身强打':fast?'快攻上篮':slow&&shooter.profile?'中投':'突破抛投';
  // Compare the very same roll with and without the direct matchup modifier.
  const roll=block?1:Math.random();
  const hit=roll<clamp(chance,.18,.82);
  const tipped=hit!==(roll<clamp(chance-advantage*.006,.18,.82));
  if(tipped)(hit?off:opp).tipped++;
  if(hit){
   const points=shot3?3:2;
   if(clutch)shooter.clutch+=points;
   off.points+=points;shooter.pts+=points;shooter.fg++;
   if(shot3)shooter.trey++;
   event=shooter.name+' '+move+'命中 +'+points;
   if(Math.random()<clamp(.60+(passer.pass+(fx.pass||0)-80)*.004+off.chem*.012,.4,.87)){
    passer.ast++;event+=' · '+passer.name+' 助攻';
   }
  }else{
   if(block)marker.blk++;
   const rebound=pick([...attack,...defense],p=>(p.boards-45)*(p.i+1)*(defense.includes(p)?3:1));
   if(attack.includes(rebound))g.ball=side;
   rebound.reb++;
   event=shooter.name+' '+move+(block?'被 '+marker.name+' 封盖':'未中')+' · '+rebound.name+' 篮板';
  }
  if(season.traits.length)event+=' · '+season.traits.join(' / ');
  if(tipped)event+=hit?' · 战术克制破局':' · 战术克制干扰';
 }
 for(const team of g.teams)for(const p of team.players){
  p.energy=Math.max(15,p.energy-(team.tactic===4?.30:team.tactic===3?.35:.32)-(p===shooter?.32:0));
 }
 g.log.unshift({side,text:clockText(g)+' · '+event});
 if(!g.time){
  if(g.period>=4&&off.points!==opp.points){
   g.done=true;
   const winner=off.points>opp.points?off:opp;
   const value=p=>p.pts+1.2*p.reb+1.6*p.ast+2*(p.stl+p.blk)-p.to-(p.fga-p.fg)*.5;
   g.mvp=winner.players.reduce((a,b)=>value(a)>=value(b)?a:b);
  }else{
   g.period++;g.time=g.period>4?300:720;g.ball=g.period%2;g.breakaway=false;
   for(const p of [...attack,...defense])p.energy=Math.min(100,p.energy+(g.period===3?12:6));
   g.log.unshift({text:clockText(g)+' · '+(g.period>4?'平局，进入加时':'本节开始')});
  }
 }
}
function starsFor(margin,assists){
 return margin<=0?0:margin<10?1:assists<20?2:3;
}
function weekNumber(now=Date.now()){
 return Math.floor((now-Date.UTC(1970,0,5))/604800000);
}
const weekNumberAtRotation=weekNumber(Date.UTC(2026,11,14));
function weekIds(w=weekNumber()){
 // Keep the previous week's progress intact across the migration.
 const first=weekNumberAtRotation;
 if(w<first)return [0,1,2].map(i=>(3*w+i)%8);
 return [0,1,2].map(i=>(8+3*(w-first)+i)%11);
}
