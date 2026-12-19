// QR matrix generated offline with python-qrcode 8.2, error correction M.
const Posters=(()=>{
 const gameURL='https://suifeng060223-byte.github.io/nba-fantasy-collector/';
 const qr=`00000000000000000000000000000000000000000
00000000000000000000000000000000000000000
00000000000000000000000000000000000000000
00000000000000000000000000000000000000000
00001111111001110010111101010011111110000
00001000001001110001100011100010000010000
00001011101010101011001101000010111010000
00001011101011001000010000100010111010000
00001011101011101011111110010010111010000
00001000001011101010000000101010000010000
00001111111010101010101010101011111110000
00000000000010110000100011010000000000000
00001011111001001110010110111011111000000
00000101110100110100101101010011011010000
00000000101011111111100001001000101000000
00000111100100011100100101110010111010000
00000100011011100011010000101101110000000
00000000110011000101001111110010010110000
00001101001011111111111010100111100100000
00000100010110101000101111101110111000000
00000011001100001100010110001101100010000
00000110110111101000100101110111011010000
00001011111111111001011000000001101100000
00001010010010111110100101101101111100000
00001111101011001100010000111001110100000
00001111010010100000010111110010000010000
00001010111010101001001011001000111100000
00001010000110111000000101010110111110000
00001011011000010011010010001111100010000
00000000000011111000000100101000101110000
00001111111000110001100001011010101100000
00001000001011110111101001111000111000000
00001011101011000101110000001111110010000
00001011101010111100101111011100110110000
00001011101011011101100010111111010000000
00001000001001000010101011000110101000000
00001111111011101010010110011101000100000
00000000000000000000000000000000000000000
00000000000000000000000000000000000000000
00000000000000000000000000000000000000000
00000000000000000000000000000000000000000`.split('\n');
 const el=id=>document.getElementById(id);
 const dialog=el('posterDialog');
 const gold='#ffda82', white='#f6f9ff', ice='#9aeaff';
 let serial=0,current;
 const wait=ms=>new Promise(resolve=>setTimeout(()=>resolve(null),ms));
 function palette(team){
  const test=document.createElement('i');
  test.dataset.goat=team;
  document.body.append(test);
  const style=getComputedStyle(test);
  const colors=['--club','--gem'].map(p=>style.getPropertyValue(p).trim());
  test.remove();
  return colors;
 }
 async function readArt(card){
  const p=card.data||player(card.id);
  if(!p)return null;
  const photos=photoOptions(p[6],true,p[0]).filter(x=>x.pixel||x.url.startsWith('images/players/')&&
   (x.action||RANK[card.rarity]<5)&&x.source&&x.license&&/CC |CC0|Public domain/i.test(x.credit));
  for(const photo of photos){
   try{
    const image=new Image();
    image.src=assetURL(photo.url);
    if(await Promise.race([image.decode().then(()=>true),wait(1600)]))return {image,photo};
   }catch{}
  }
  return null;
 }
 function draw(info,art){
  const canvas=document.createElement('canvas');
  canvas.width=1080;canvas.height=1440;
  const ctx=canvas.getContext('2d');
  function paint(x,y,w,h,a,b){
   if(b){
    const g=ctx.createLinearGradient(x,y,x+w,y+h);
    g.addColorStop(0,a);g.addColorStop(1,b);ctx.fillStyle=g;
   }else ctx.fillStyle=a;
   ctx.fillRect(x,y,w,h);
  }
  function text(value,x,y,size,color=white,max=940,weight=800){
   ctx.fillStyle=color;
   ctx.font=weight+' '+size+'px system-ui,sans-serif';
   ctx.fillText(String(value),x,y,max);
  }
  function portrait(i,x,y,w,h,playerName){
   paint(x,y,w,h,'#162d4e','#080f1c');
   const img=art[i]?.image;
   if(img){
    const ratio=Math.min(w/img.naturalWidth,h/img.naturalHeight);
    const a=ratio*img.naturalWidth,b=ratio*img.naturalHeight;
    ctx.imageSmoothingEnabled=!art[i].photo.pixel;
    ctx.drawImage(img,x+(w-a)/2,y+(h-b)/2,a,b);
   }else{
    ctx.textAlign='center';
    text(playerName.split(' · ')[0].split(' ').map(n=>n[0]).slice(0,2).join(''),x+w/2,y+h*.65,Math.round(h*.44),ice,w*.85);
    ctx.textAlign='left';
   }
  }
  paint(0,0,1080,1440,'#193758','#050b18');
  for(let i=0;i<20;i++){
   ctx.beginPath();ctx.arc(990,105,90+i*28,0,Math.PI*2);
   ctx.strokeStyle='#c1e9ff15';ctx.lineWidth=2;ctx.stroke();
  }
  paint(62,58,66,8,gold);
  text('NBA 梦幻收藏家     /     '+info.label,62,118,34,ice);
  const name=String(state.teamName||'我的梦幻首发');
  if(info.kind==='lineup'){
   text(name,62,207,68,white,720);
   text('均分 '+info.average,802,198,42,gold,218);
   text('默契组合   '+info.pairs,64,266,32,gold);
   info.cards.forEach((c,i)=>{
    const p=c.data,y=305+i*176,[a,b]=palette(p[1]);
    paint(60,y,960,158,a,'#090f20');
    paint(60,y,7,158,b);
    portrait(i,82,y+7,154,144,p[6]);
    text(POS[i]+'   /   '+p[1]+'   /   '+p[7],263,y+53,27,b,565);
    text(p[6],263,y+120,44,white,563);
    text(getOVR(c),865,y+83,68,gold,138);
    text(c.rarity,865,y+126,26);
   });
  }else if(info.kind==='card'){
   const c=info.cards[0],p=c.data,[a,b]=palette(p[1]);
   paint(63,170,954,989,b,white);
   paint(72,179,936,971,a,'#070d19');
   for(let j=0;j<40;j++)paint(78+j*23,182+(j*127)%124,3,3,b);
   text((c.rarity==='GOAT'?'♛  ':'')+c.rarity+'    /    '+p[1]+'    /    '+p[2],114,283,52,white,638);
   text(getOVR(c),810,290,88,gold,155);
   portrait(0,112,328,856,591,p[6]);
   text(p[6],112,1017,64,white,857);
   text(p[7],112,1092,35,b,850);
  }else{
   const {teams,mvp,opponent,verdict}=info;
   const won=teams[0].points>teams[1].points;
   text(name+'    VS    '+opponent,62,210,46,white);
   text(teams[0].points+' : '+teams[1].points,58,355,126,gold,710);
   text(won?'胜利':'落败',840,336,60);
   text(verdict,65,431,40,ice);
   paint(60,490,960,235,'#3c4261','#121b30');
   portrait(0,79,505,200,205,mvp.name);
   text('MVP   /   全场最佳',312,555,31,gold);
   text(mvp.name,312,624,45,white,684);
   text(mvp.pts+' 分    '+mvp.reb+' 篮板    '+mvp.ast+' 助攻',312,687,32);
   text('我方首发',66,807,32,ice);
   text('得分        篮板        助攻        抢断        盖帽',493,807,28,ice,510);
   teams[0].players.forEach((p,i)=>{
    const y=875+65*i;
    text(p.name,66,y,30,white,399);
    [p.pts,p.reb,p.ast,p.stl,p.blk].forEach((v,j)=>text(v,502+j*114,y,31,gold));
   });
  }
  paint(60,1195,961,2,'#7394b5');
  text(Album.badge()||'打造你的传奇阵容',64,1254,33,gold,735);
  text(gameURL,64,1306,25,white,765);
  const credits=[...new Set(art.filter(Boolean).map(x=>x.photo.credit))];
  if(credits.length){
   text('图像 · '+credits.slice(0,3).join(' / '),65,1350,19,ice,770,500);
   text(credits.slice(3).join(' / ')+'    资料照未必同赛季 · 许可见站内「图片署名」',65,1388,19,ice,765,500);
  }
  if(el('withQR').checked){
   paint(850,1230,164,164,'white');
   qr.forEach((row,y)=>[...row].forEach((v,x)=>{if(v==='1')paint(850+4*x,1230+4*y,4,4,'#000')}));
  }
  return canvas.toDataURL('image/png');
 }
 async function generate(info){
  current=info;
  const token=++serial;
  if(!dialog.open)dialog.showModal();
  el('posterStatus').textContent='正在本地生成海报…';
  el('posterImage').hidden=el('savePNG').hidden=true;
  const art=await Promise.all(info.cards.map(readArt));
  if(token!==serial)return;
  let png;
  try{png=draw(info,art)}catch{png=draw(info,[])}
  el('posterImage').src=el('savePNG').href=png;
  el('posterImage').hidden=el('savePNG').hidden=false;
  el('posterStatus').textContent='可长按图片保存。无适用授权或缺图时用球员首字母。';
 }
 function lineup(){
  const cards=lineupMetrics().chosen;
  if(cards.length!==5)return alert('请先配置完整的五人阵容。');
  generate({kind:'lineup',label:'首发阵容',cards,average:(cards.reduce((s,c)=>s+getOVR(c),0)/5).toFixed(1),
   pairs:links(cards).active.map(x=>x.title).join(' · ')||'自由搭配'});
 }
 function card(c){
  generate({kind:'card',label:'球星收藏',cards:[{...c,data:player(c.id)}]});
 }
 function report(g,opponent,verdict){
  const p=player(g.mvp.cardId||g.mvp.name);
  generate({kind:'report',label:'比赛战报',teams:g.teams,opponent,verdict,mvp:g.mvp,
   cards:[{id:g.mvp.cardId||g.mvp.name,data:p||[g.mvp.name,'',null,0,'普通','',g.mvp.name],rarity:g.mvp.tier||'普通'}]});
 }
 el('withQR').onchange=()=>generate(current);
 el('teamName').value=state.teamName||'';
 el('teamName').oninput=e=>{state.teamName=e.target.value.slice(0,18);persist()};
 dialog.onclose=()=>{serial++;current=null;el('posterImage').removeAttribute('src');el('savePNG').removeAttribute('href')};
 return {card,lineup,report};
})();
