// Non-navigating attribution. The complete file and license references are text only.
(()=>{
 const el=id=>document.getElementById(id);
 const panel=el('credits'),search=el('creditFilter'),rows=el('creditRows'),more=el('moreCredits');
 let limit=24;
 function render(){
  if(packaged.pixelOnly){
   rows.replaceChildren();
   for(const v of seasonCards.filter(v=>photoKey(v.name).includes(photoKey(search.value)))){
    const item=document.createElement('p');
    item.textContent=v.name+' · '+v.season+' · '+v.imageId;
    rows.append(item);
   }
   more.hidden=true;
   return;
  }
  const people=[...localPhotos.values()].filter(p=>photoKey(p.name).includes(photoKey(search.value)));
  rows.replaceChildren();
  for(const p of people.slice(0,limit)){
   const section=document.createElement('section'),h=document.createElement('strong');
   h.textContent=p.name;section.append(h);
   for(const [kind,photo] of [['头像',p.portrait],['比赛照',p.action],...Object.entries(p.actionByCard||{})]){
    if(!photo)continue;
    const line=document.createElement('div');
    line.textContent=[kind,photo.credit,photo.source,photo.license].join(' · ');
    section.append(line);
   }
   rows.append(section);
  }
  if(!people.length)rows.textContent='未找到对应照片。';
  more.hidden=limit>=people.length;
 }
 el('showCredits').onclick=()=>{search.value='';limit=24;render();panel.showModal();panel.scrollTop=0};
 more.onclick=()=>{limit+=24;render()};
 search.oninput=()=>{limit=24;render()};
})();
