// A private ballot for the last rated game. No synthetic community scores.
function gradePerformance(p,won){
 const misses=p.fga-p.fg;
 const grade=4.85+.075*p.pts+.095*p.reb+.135*p.ast+.23*(p.stl+p.blk)-.18*p.to-.15*misses+(won?.35:0);
 let note;
 if(p.clutch>=6&&won)note='关键时刻接管比赛，末段拿下 '+p.clutch+' 分。';
 else if(p.fga>=8&&p.fg/p.fga<.32)note='手感冰凉，今天的篮筐加了盖。';
 else if(p.blk>=3&&p.reb>=10)note='禁区是他的地盘，篮板和封盖都没落下。';
 else if(p.trey>=4&&p.trey/p.tpa>=.5)note='三分线外也在射程之内，命中 '+p.trey+' 记。';
 else if(p.fg>=7&&p.fg/p.fga>=.65)note='今天的篮筐像大海一样宽。';
 else if(p.ast>=10)note='队友只管跑，球自然会到。';
 else if(p.stl+p.blk>=4)note='防线的核心，抢断加盖帽达到 '+(p.stl+p.blk)+' 次。';
 else if(p.to>=5)note='球权有点烫手，下场得控制失误。';
 else if(won&&grade<6)note='球队赢了，他还有提升空间。';
 else note=p.pts+' 分、'+p.ast+' 助攻，'+(p.reb>=8?'篮板保护也很到位。':p.pts>=20?'是进攻端的重要火力。':'继续寻找比赛节奏。');
 return {grade:clamp(grade,1,10).toFixed(1),note};
}
function reviews(g,title,pct){
 return `<details class="reviews" open><summary>赛后打分 · 仅保存在本机</summary>${g.teams.map((team,i)=>
  `<h3>${i?title:'梦幻首发'}</h3><div class="duos">${team.players.map(p=>{
   const {grade,note}=gradePerformance(p,team.points>g.teams[1-i].points);
   const data=player(p.cardId||p.name)||[p.name,'',null,0,'普通','',p.name];
   const id=i*5+p.i;
   return `<div class="review"><div>${portraitHTML(data,p.tier||'普通')}</div>
    <div><b>${p===g.mvp?'🏆 MVP · ':''}${p.name}</b>
    <p>${p.pts} 分 · ${p.reb} 板 · ${p.ast} 助 · ${p.stl} 断 · ${p.blk} 帽 · ${p.to} 失误</p>
    <p>投篮 ${pct(p.fg,p.fga)}<br>三分 ${pct(p.trey,p.tpa)}</p>
    <strong>系统 ${grade}</strong> <label>我的评分<select data-vote="${id}" aria-label="${p.name} 个人评分"><option value="">未评</option>${Array.from({length:10},(_,k)=>`<option ${g.votes?.[id]===k+1?'selected':''}>${k+1}</option>`).join('')}</select></label>
    <p>${note}</p></div></div>`;
  }).join('')}</div>`).join('')}</details>`;
}
