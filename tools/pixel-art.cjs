// Original static sprite artwork. Integer scanlines, manually posed silhouettes,
// no photo inputs, external art, team logos, fonts or interpolated edges.
const {PNG}=require('pngjs'), fs=require('node:fs');
const cards=JSON.parse(fs.readFileSync('data/seasons.js','utf8').split('=')[1].trim().slice(0,-1));
// Torso center at shoulders, waist drift, width, facing, elbows & hands,
// ball, kit, hair, beard, wrist & sleeve, accessory. Coordinates in a 160x128 frame.
const poses=[
 [84,59,16,23,-1, 36,50,36,24, 122,81,141,70, 41,17,'wine','crop',1,'l','band'],
 [69,53,-7,25,1, 54,62,100,47, 112,62,128,46, 115,40,'gold','high',3,'R',''],
 [72,66,21,20,1, 35,73,19,91, 111,44,132,30, 126,20,'violet','fro',0,'r',''],
 [65,64,23,21,1, 57,38,89,21, 115,50,110,26, 101,17,'gold','bald',1,'R',''],
 [85,57,-24,20,1, 47,80,31,58, 124,56,135,30, 128,23,'red','low',0,'l',''],
 [96,69,-23,22,-1, 41,52,48,26, 102,36,71,22, 59,17,'white','bald',0,'L',''],
 [69,62,-12,26,1, 34,38,49,22, 114,47,139,63, 59,16,'stripe','low',0,'l',''],
 [82,76,4,30,-1, 39,47,65,24, 122,42,92,22, 78,18,'gold','bald',1,'r',''],
 [71,72,7,18,1, 59,43,88,26, 108,41,97,18, 99,15,'blue','curl',1,'l',''],
 [88,55,16,21,-1, 44,67,26,48, 116,106,76,104, 63,103,'navy','curly',2,'r',''],
 [74,53,-21,18,1, 35,66,20,55, 120,74,119,98, 124,109,'sky','crop',1,'R',''],
 [92,62,15,20,-1, 41,46,24,24, 130,36,138,17, 20,15,'blue','high',2,'L',''],
 [84,58,20,19,-1, 44,70,31,91, 127,67,143,87, 37,103,'red','crop',0,'l',''],
 [76,65,-12,20,1, 52,110,87,105, 120,95,113,95, 100,99,'ny','locks',2,'R',''],
 [83,61,-21,21,1, 47,87,16,69, 123,54,134,39, 135,28,'white','low',1,'l',''],
 [83,56,16,22,-1, 37,71,29,49, 116,107,79,99, 43,55,'black','crop',2,'R',''],
 [77,72,-6,18,-1, 31,42,47,23, 83,46,70,27, 58,16,'stripe','low',1,'l',''],
 [71,56,12,21,1, 38,82,26,64, 113,53,131,49, 140,44,'rocket','bald',1,'L',''],
 [73,57,-18,17,1, 43,101,80,104, 112,77,137,92, 96,101,'ink','braids',1,'R','band'],
 [84,49,9,18,-1, 46,74,29,69, 116,98,77,91, 44,66,'ice','rows',2,'R','band']
];
const kits={
 wine:['a01539','570f35','e7344e','ffe884'],gold:['ffba17','cb6013','ffef56','471778'],
 violet:['602890','301450','9952de','ffe855'],red:['dc1836','860f29','ff4850','ffffff'],
 white:['e9e9ee','8894b9','ffffff','db1233'],stripe:['2163cf','162664','349dfe','ffffff'],
 blue:['174dcb','142278','368dff','ffe038'],navy:['152652','0c163b','385194','ffda46'],
 sky:['218ce4','214a96','52d3ff','fffcf5'],ny:['2246c1','122875','457dff','ff872b'],
 black:['21263d','0b1023','454b5b','ef3341'],rocket:['d62139','8a132e','ff565c','ffffff'],
 ink:['1e2539','0a0e1c','414863','fff2d1'],ice:['70caf4','3472b0','adf4ff','ffda41']
};
const nums=['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717'];
const ink='090e24',snow='fffbdc';
function draw(i){
 const img=new PNG({width:160,height:174});
 let seed=2401+i*1781;
 const rand=n=>(seed=seed*16807%2147483647)%n;
 const colors={};
 function dot(x,y,c){
  x=Math.round(x);y=Math.round(y);if(x<0||x>=160||y>=162||y< -12)return;
  img.data.writeUInt32BE(colors[c]??=parseInt(c+'ff',16),4*((y+12)*160+x));
 }
 function rect(x,y,w,h,c){for(let j=0;j<h;j++)for(let k=0;k<w;k++)dot(x+k,y+j,c)}
 function oval(x,y,w,h,c){
  for(let j=-h;j<=h;j++){let k=Math.floor(Math.sqrt(1-(j/h)**2)*w);rect(x-k,y+j,k*2+1,1,c)}
 }
 function line(x,y,X,Y,c,r=0){
  const n=Math.max(1,Math.ceil(Math.hypot(X-x,Y-y)));
  for(let j=0;j<=n;j++){let a=x+(X-x)*j/n,b=y+(Y-y)*j/n;r?oval(a,b,r,r,c):dot(a,b,c)}
 }
 function poly(c,...v){
  for(let y=Math.max(-12,Math.min(...v.filter((_,j)=>j%2)));y<162;y++){
   const hits=[];
   for(let j=0;j<v.length;j+=2){
    let x=v[j],a=v[j+1],k=(j+2)%v.length,X=v[k],b=v[k+1];
    if((a<=y)!==(b<=y))hits.push(x+(X-x)*(y-a)/(b-a));
   }
   hits.sort((a,b)=>a-b);
   for(let j=0;j<hits.length;j+=2)rect(Math.round(hits[j]),y,Math.round(hits[j+1])-Math.round(hits[j])+1,1,c);
  }
 }
 const [x,y,lean,baseWidth,d,l,m,u,v,r,s,U,V,bx,by,kit,hair,beard,sleeve,band]=poses[i];
 // Shoulder span, waist, upper arm, temple, jaw, chin depth, brow, nose, expression.
 const [w,belt,muscle,temple,jaw,chin,brow,nose,mouth]=[
  [27,19,8,14,10,16,3,6,1],[34,28,11,16,14,18,2,5,0],
  [20,15,6,12,8,15,2,4,2],[26,20,8,13,10,17,3,5,1],
  [24,16,7,12,8,16,3,4,3],[29,22,9,14,11,17,2,5,0],
  [30,22,10,14,12,16,2,6,1],[39,35,14,18,16,18,3,7,2],
  [18,15,5,12,7,14,1,3,0],[24,20,8,13,9,15,2,4,1],
  [17,14,5,11,7,18,2,4,0],[22,17,7,12,8,19,3,5,1],
  [23,16,8,13,9,15,3,5,1],[26,22,8,14,11,16,1,5,0],
  [25,17,8,13,11,17,2,5,2],[30,23,10,15,14,18,3,6,0],
  [20,15,6,12,8,17,1,4,0],[26,21,8,13,10,18,1,5,1],
  [16,13,5,11,7,14,3,4,2],[20,16,6,12,9,16,2,4,0]
 ][i];
 const [cloth,shade,hi,trim]=kits[kit],glow=['red','wine','rocket','black','ink'].includes(kit)?'fe4253':kit==='gold'||kit==='violet'?'c875ff':'50ceff';
 const [dark,skin,sun,light]=i===8||i===9?['834134','c47349','f1a463','ffdc91']:[6,7,10,11,14,15].includes(i)?['4b202c','814031','b96439','f9aa63']:['5a2430','9c4b31','dc7743','ffc077'];
 rect(0,-12,160,174,'0b0e26');
 // Arena rafters, upper deck, scoreboard lights and split-tone speed trails.
 for(let j=0;j<8;j++){
  let a=rand(180)-10;poly(j%2?'152047':'1a2556',a-4,-12,a+5,-12,84+rand(60),123);
 }
 for(let j=0;j<160;j++){
  let a=rand(160),b=rand(112);
  rect(a,b,rand(3)+1,1,['3e4572','282e5b','233b7e','4f67a2'][rand(4)]);
 }
 const sl=d*(6+i%6);
 for(let j=0;j<160;j++){
  let h=64+Math.round(sl*(j-80)/80+7*Math.cos(j/40));
  rect(j,h,1,128,'09112b');rect(j,h,1,3,shade);rect(j,h+3,1,1,glow);
  if(j%6<4)rect(j,h+1,1,1,snow);
 }
 for(let j=0;j<480;j++)rect(rand(160),76+rand(52),rand(3)+1,rand(2)+1,['252955','18224a','303260',glow,'405388','211d43'][rand(6)]);
 for(const a of [10,126])for(let q=0;q<5;q++){
  const h=(a<50?18:31)+i%4*4-q*d*2;
  oval(a+q*6,h,7,6,'394778');oval(a+q*6,h,4,4,'8496d2');rect(a+q*6-2,h-2,5,4,snow);
 }
 for(let j=0;j<20;j++){
  let a=rand(160),b=rand(128);line(a,b,a+d*(rand(20)+5),b-7,j%3?glow:cloth);
  if(j%4===0){rect(a-2,b,5,1,snow);rect(a,b-2,1,5,snow)}
 }
 // Rim in the distance on overhead finishes.
 if([0,2,4,6,7,14].includes(i)){
  const rim=[0,7].includes(i)?15:144;
  const offset=i===7?0:10;
  for(let j=-15;j<16;j+=6){
   line(rim+j,offset+15,rim+Math.round(j*.55)+4,offset+33,'8394be');
   line(rim+j,offset+15,rim+Math.round(j*.55)-4,offset+33,'cadcf5');
  }
  rect(rim-17,offset+12,35,4,'bf3925');
  rect(rim-17,offset+12,35,1,'ffbe50');
  rect(rim-10,offset+33,21,1,'8394be');
 }
 function arm(side,ex,ey,hx,hy,front=false){
  const a=x+side*(w-4),b=y+6,z=muscle;
  const covered=sleeve===(side===-1?'L':'R'),wrist=sleeve.toLowerCase()===(side===-1?'l':'r');
  for(const [t,c] of [[2,ink],[1,glow],[0,dark]]){
   if(!front)line(a,b,ex,ey,c,z+t);line(ex,ey,hx,hy,c,z-1+t);
  }
  if(!front){
  line(a,b-1,ex,ey,skin,z-1);oval(a,b,z+2,z+2,skin);
  line(a,b-3,ex,ey-2,sun,Math.max(2,z-4));oval(a,b-4,z-1,3,sun);
  line(a-3,b-6,a+2,b-6,light,1);
  }
  line(ex,ey,hx,hy,covered?'161931':skin,z-1);
  line(ex,ey-2,hx,hy-2,covered?'343a5a':sun,2);
  line(ex,ey-4,(ex+hx)/2,(ey+hy)/2-4,covered?'707199':light);
  if(wrist)line(.34*ex+.66*hx,.34*ey+.66*hy,.22*ex+.78*hx,.22*ey+.78*hy,covered?ink:trim,z-1);
  oval(hx,hy,6,6,dark);oval(hx,hy-1,5,5,sun);
  if(Math.hypot(hx-bx,hy-by)>19)for(let j=0;j<4;j++)line(hx,hy+j-2,hx+side*(10-j),hy+j*2-5,skin,1);
 }
 arm(-1,l,m,u,v);arm(1,r,s,U,V);
 const z=x+lean;
 // Jersey with offset waist, ribbing, seams and varsity digits.
 poly(ink,x-w,y,x-10,y-4,x+11,y-4,x+w,y,x+w-2,y+23,z+belt,139,z-belt,139,x-w+2,y+23);
 poly(shade,x-w+2,y,x,y-3,x+w-2,y,x+w-4,y+23,z+belt-3,136,z-belt+2,136,x-w+4,y+21);
 poly(cloth,x-w+6,y,x+9,y-3,x+w-7,y+7,z+belt-8,129,z-belt+8,129,x-w+7,y+25);
 poly(hi,x-w+5,y+1,x-10,y-3,x-4,y+13,x-w+10,y+9);
 poly(hi,x+7,y+6,x+w-7,y,x+w-8,y+16);
 if(kit==='stripe')for(let j=-12;j<=12;j+=6)line(x+j,y+3,z+j,129,'6089db');
 for(const sign of [-1,1]){
  line(x+sign*(w-3),y+1,x+sign*(w-5),y+17,trim,1);
  line(x+sign*(w-5),y+17,z+sign*(belt-3),129,hi);
  line(x,y+12,x+sign*11,y-2,trim,2);
 }
 const neck=muscle+2;
 poly(dark,x-neck,y-18,x+neck,y-18,x+neck,y,x,y+11,x-neck,y);
 poly(skin,x-neck,y-11,x-2,y+4,x-1,y+8,x-neck,y);
 for(const side of [-1,1]){
  line(x+side*11,y+15,x+side*(w-7),y+11,hi);
  line(x+side*12,y+17,x+side*(w-6),y+13,shade);
 }
 const digits=String(cards[i].number),cx=x+Math.round(lean*.35);
 for(const [offset,c] of [[1,ink],[0,trim]]){
  [...digits].forEach((a,k)=>[...nums[+a]].forEach((bits,j)=>{
   for(let q=0;q<3;q++)if((+bits)&(4>>q))rect(cx-digits.length*6+12*k+3*q+offset,y+19+3*j+offset,3,3,c);
  }));
 }
 for(let j=0;j<3;j++)line(z-13,y+52+j*4,z+13-j*5,y+44+j*6,shade,1);
 // Belt, shorts and court reflection
 for(let j=0;j<7;j++)rect(0,130+j*5,160,1,j===1?glow:'292e55');
 const waist=y+61;
 poly(ink,z-belt,waist-3,z+belt,waist-3,z+belt+10,164,z-belt-10,164);
 poly(shade,z-belt+2,waist,z+belt-2,waist,z+belt+8,164,z-belt-8,164);
 poly(cloth,z-belt+5,waist+2,z+belt-7,waist+2,z+belt,164,z-belt-5,164);
 for(let a=-1;a<=1;a+=2)line(z+a*(belt-3),waist+1,z+a*(belt+4),161,trim,1);
 rect(z-belt,waist-2,2*belt,5,shade);rect(z-belt,waist,2*belt,2,trim);
 poly(shade,z+6,waist+4,z-3,waist+25,z-7,162,z+4,162);
 line(z-belt+3,waist+7,z-6,waist+12,hi);
 line(z+belt-3,waist+6,z+6,waist+14,shade,1);
 // Simplified comic profile, pixel hair silhouettes and edge lights.
 const fx=x-Math.round(lean*.16),fy=y-18;
 function face(c,...coords){poly(c,...coords.map((a,j)=>j%2?fy+a:fx+a*d))}
 function hline(a,b,A,B,c,t=0){line(fx+d*a,fy+b,fx+d*A,fy+B,c,t)}
 if(hair==='locks'||hair==='braids')for(let a=0;a<5;a++)hline(-8+a*2,-8,-22+a*3,11+a*2,ink,2);
 // Three-quarter head. Draw the cheek planes, far eye and jaw separately.
 const f=temple;
 const eye=[0,1,1,2,0,1,1,2,0,0,1,1,1,0,1,2,2,2,0,1][i];
 oval(fx,fy-4,f+1,15,glow);
 oval(fx,fy-4,f,14,skin);
 face(ink,-f,-3,f,-3,f-1,9,jaw,chin-2,4,chin+2,-jaw,chin-3,-f,5);
 face(dark,-f+1,-5,f-1,-6,f-2,9,jaw-1,chin-3,4,chin,-jaw+1,chin-4,-f+1,4);
 face(skin,-f+4,-10,0,-15,f-3,-10,f-2,7,jaw-1,chin-4,3,chin-2,-jaw+3,chin-7);
 face(sun,-f+6,-9,1,-14,f-4,-10,f-2,-5,4,-2,-5,-4);
 face(sun,-7,3,1,2,3,6,-3,9);
 face(light,f-4,-10,f-2,-5,f-2,4,f-5,2);
 oval(fx-d*(f-1),fy+2,3,5,skin);
 hline(-f,0,-f+2,4,dark,1);
 // Eyes, brow angle and gaze.
 const gaze=[0,1,1,0,1,0,1,0,0,1,1,0,1,0,0,1,0,1,1,0][i];
 for(const [left,right] of [[-7,1],[6,f-2]]){
  const mid=Math.round((left+right)/2);
  hline(left,-1,right,-1,dark,1);
  hline(left+1,0,right-1,0,snow,1);
  hline(left,1,right,1,eye===2?dark:skin);
  hline(mid+gaze,-1,mid+gaze,0,ink,1);
  hline(left,-1,right,-1,ink);
  hline(left,left<0?-2-brow:-2,right,left<0?-2:-2-brow,ink,1);
  if(i%2)hline(left,3,mid,4,dark);
 }
 face(dark,4,-1,4+nose,6,1,6,3,3);
 hline(4,0,6,4,light,1);hline(2,6,6,6,ink);
 const lip=chin-6;
 hline(-3,lip,8,lip-1,ink,1);
 if(mouth)hline(-2,lip,7,lip-1,snow);
 if(mouth>=2)hline(-1,lip+2,6,lip+1,ink,1);
 if(mouth===3)face('f34a57',1,lip+1,5,lip+1,5,lip+6,2,lip+7);
 if(beard===1){
  hline(0,chin-2,5,chin-2,ink,1);hline(-2,lip-2,7,lip-3,dark);
 }else if(beard){
  const length=beard===3?7:beard===2?3:0;
  face(ink,-f+2,1,-jaw+3,chin-7,2,chin-3,jaw-1,chin-6,jaw,chin-1,4,chin+length+1,-jaw,chin-3);
  hline(-2,lip-2,7,lip-3,ink);
  if(length)for(let k=-5;k<8;k+=3)hline(k,chin-2,k+1,chin+length-2,'3d2b37');
 }
 if(i===5||i===4)hline(-2,lip-2,7,lip-3,ink);
 if(i===7)hline(-3,chin-2,8,chin-3,ink,2);
 if(i%2&&hair==='bald')hline(-6,-9,5,-10,dark);
 if(hair==='fro')oval(fx,fy-18,19,12,'9461c2');
 if(hair==='bald'){hline(-8,-12,-2,-15,light,1);hline(-1,-15,6,-13,sun,1)}
 else {
  const h={fro:12,curl:4,curly:7,high:1,low:1,locks:6}[hair]||3;
  face(ink,-14,2,-14,-12,-8,-15-h,6,-15-h,12,-11,11,-8,2,-10,-5,-7,-7,1,-9,-3);
  for(let j=0;j<13;j++){
   let a=j*2-12,b=-Math.round(Math.sqrt(1-a*a/169)*(10+h))-4;
   oval(fx+d*a,fy+b,h>4?4:2,h>4?4:2,ink);
   if(j%2===0||hair==='rows')hline(a,b-1,a-2,b+2,'364062',1);
  }
  if(hair==='fro'){oval(fx-12*d,fy-9,6,9,ink);oval(fx+12*d,fy-14,5,6,ink)}
  if(hair==='rows'||hair==='braids')for(let j=0;j<4;j++)hline(-13,-4-j*2,7-j*3,-14,'704337');
 }
 if(hair==='locks'){
  for(let a=0;a<5;a++)hline(-14+a*2,-7,-23+3*a,11+3*a,'b77f5e',1);
 }
 if(band){hline(-f,-8,f,-7,kit==='wine'?cloth:snow,2);hline(-10,-9,9,-8,hi)}
 if([1,13,18].includes(i))arm(-1,l,m,u,v,true);
 if([9,15,19].includes(i))arm(1,r,s,U,V,true);
 // Ball seams are drawn on a hemisphere.
 oval(bx,by,14,14,ink);oval(bx,by,13,13,'9d341c');oval(bx-1,by-2,12,11,'ee6025');oval(bx-3,by-6,8,5,'ffa83a');
 for(let j=-12;j<=12;j++){
  let a=(i%5-2)*.29,pt=(h,k)=>dot(bx+h*Math.cos(a)-k*Math.sin(a),by+h*Math.sin(a)+k*Math.cos(a),'421d26');
  pt(j,1);pt(1,j);
  if(Math.abs(j)<=10){pt(7+j*j*.012,j);pt(-6-j*j*.035,j)}
 }
 line(bx-7,by-8,bx-3,by-10,snow);
 for(const [a,b] of [[u,v],[U,V]])if(Math.hypot(a-bx,b-by)<21){
  const angle=Math.atan2(b-by,a-bx);
  for(let j=-1;j<=1;j++){
   let dx=Math.cos(angle+j*.22),dy=Math.sin(angle+j*.22);
   line(bx+dx*14,by+dy*14,bx+dx*9,by+dy*9,dark,1);
   line(bx+dx*14,by+dy*14-1,bx+dx*9,by+dy*9-1,light);
  }
 }
 return img;
}
const root='images/pixel/';
fs.mkdirSync(root,{recursive:true});
cards.forEach((c,i)=>fs.writeFileSync(root+c.imageId+'.png',PNG.sync.write(draw(i))));
