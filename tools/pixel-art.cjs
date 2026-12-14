// Original static sprite artwork. Integer scanlines, manually posed silhouettes,
// no photo inputs, external art, team logos, fonts or interpolated edges.
const {PNG}=require('pngjs'), fs=require('node:fs');
const cards=JSON.parse(fs.readFileSync('data/seasons.js','utf8').split('=')[1].trim().slice(0,-1));
// Torso center at shoulders, waist drift, width, facing, elbows & hands,
// ball, kit, hair, beard, wrist & sleeve, accessory. Coordinates in a 160x128 frame.
const poses=[
 [84,59,16,23,-1, 36,50,36,24, 122,81,141,70, 41,17,'wine','crop',1,'l','band'],
 [69,53,-7,25,1, 54,76,99,64, 109,74,124,61, 114,57,'gold','high',3,'R',''],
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
 const [x,y,lean,w,d,l,m,u,v,r,s,U,V,bx,by,kit,hair,beard,sleeve,band]=poses[i];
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
  const a=x+side*(w-4),b=y+6,z=Math.floor(w/4)+2;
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
 poly(ink,x-w,y,x-10,y-4,x+11,y-4,x+w,y,x+w-2,y+23,z+w,139,z-w,139,x-w+2,y+23);
 poly(shade,x-w+2,y,x,y-3,x+w-2,y,x+w-4,y+23,z+w-3,136,z-w+2,136,x-w+4,y+21);
 poly(cloth,x-w+6,y,x+9,y-3,x+w-7,y+7,z+w-8,129,z-w+8,129,x-w+7,y+25);
 poly(hi,x-w+5,y+1,x-10,y-3,x-4,y+13,x-w+10,y+9);
 poly(hi,x+7,y+6,x+w-7,y,x+w-8,y+16);
 if(kit==='stripe')for(let j=-12;j<=12;j+=6)line(x+j,y+3,z+j,129,'6089db');
 for(const sign of [-1,1]){
  line(x+sign*(w-3),y+1,x+sign*(w-5),y+17,trim,1);
  line(x+sign*(w-5),y+17,z+sign*(w-3),129,hi);
  line(x,y+12,x+sign*11,y-2,trim,2);
 }
 poly(dark,x-8,y-14,x+7,y-14,x+9,y,x,y+9,x-9,y);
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
 poly(ink,z-w,waist-3,z+w,waist-3,z+w+10,164,z-w-10,164);
 poly(shade,z-w+2,waist,z+w-2,waist,z+w+8,164,z-w-8,164);
 poly(cloth,z-w+5,waist+2,z+w-7,waist+2,z+w,164,z-w-5,164);
 for(let a=-1;a<=1;a+=2)line(z+a*(w-3),waist+1,z+a*(w+4),161,trim,1);
 rect(z-w,waist-2,2*w,5,shade);rect(z-w,waist,2*w,2,trim);
 poly(shade,z+6,waist+4,z-3,waist+25,z-7,162,z+4,162);
 line(z-w+3,waist+7,z-6,waist+12,hi);
 line(z+w-3,waist+6,z+6,waist+14,shade,1);
 // Simplified comic profile, pixel hair silhouettes and edge lights.
 const fx=x-Math.round(lean*.16),fy=y-18;
 function face(c,...coords){poly(c,...coords.map((a,j)=>j%2?fy+a:fx+a*d))}
 function hline(a,b,A,B,c,t=0){line(fx+d*a,fy+b,fx+d*A,fy+B,c,t)}
 if(hair==='locks'||hair==='braids')for(let a=0;a<5;a++)hline(-8+a*2,-8,-22+a*3,11+a*2,ink,2);
 oval(fx,fy-2,15,17,glow);
 if(hair==='fro')oval(fx,fy-12,19,17,'9461c2');
 if(['curly','locks','curl'].includes(hair))oval(fx,fy-9,16,12,glow);
 oval(fx,fy-2,14,16,ink);oval(fx,fy-3,13,14,skin);
 face(dark,-12,-5,11,-7,13,2,15,5,12,7,11,15,4,17,-8,10);
 face(skin,-7,-9,10,-11,12,1,15,5,10,7,10,13,5,14,-4,9);
 face(sun,-7,-9,8,-12,12,-4,6,-3,3,0,-2,1,-6,-1);
 face(sun,3,2,9,2,13,6,7,5,2,8,-1,4);
 hline(9,-9,11,-5,light,1);hline(10,1,14,5,light);
 oval(fx-d*9,fy+2,3,4,sun);hline(-10,1,-8,3,dark);
 hline(1,-3,10,-1,ink,1);hline(4,0,9,0,snow);hline(8,-1,8,1,ink);
 hline(3,9,10,8,dark,1);hline(6,8,9,8,snow);
 if(beard){face(ink,-8,2,-2,9,3,12,11,11,10,14+beard*2,4,15+beard*2,-4,12,-8,8);
 hline(5,7,10,7,ink);if(beard>1)hline(-5,7,0,13,'392634',1)}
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
 if(band){hline(-13,-8,12,-7,kit==='wine'?cloth:snow,2);hline(-10,-9,9,-8,hi)}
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
