// Read the same catalog that supplies the cards, including in the one-file edition.
(()=>{
 const dialog=document.getElementById('credits');
 const rows=document.getElementById('creditRows');
 const search=document.getElementById('creditFilter');
 const more=document.getElementById('moreCredits');
 let limit=30;
 function link(label,url){
  const a=document.createElement('a');
  a.textContent=label;
  a.href=url;a.rel='noopener noreferrer';a.target='_blank';
  return a;
 }
 function render(){
  const people=[...localPhotos.values()].filter(p=>photoKey(p.name).includes(photoKey(search.value)));
  rows.replaceChildren();
  for(const person of people.slice(0,limit)){
   const block=document.createElement('section');
   const title=document.createElement('strong');
   title.textContent=person.name;
   block.append(title);
   const head=person.portrait||(person.nbaId&&{source:'https://www.nba.com/player/'+person.nbaId,credit:'NBA.com'});
   const images=[['头像',head],['比赛照',person.action],...Object.entries(person.actionByCard||{})];
   for(const [label,item] of images){
    if(!item)continue;
    const row=document.createElement('div');
    row.append(label+' · '+item.credit+' ',link('来源',item.source),' ',
     item.license?link('许可',item.license):'未记录再分发许可');
    block.append(row);
   }
   rows.append(block);
  }
  if(!people.length)rows.textContent=photoCatalogReady?'未找到对应的本地照片。':'正在加载图片清单…';
  more.hidden=limit>=people.length;
 }
 document.getElementById('showCredits').onclick=()=>{
  search.value='';limit=30;render();dialog.showModal();dialog.scrollTop=0;
 };
 search.oninput=()=>{limit=30;render()};
 more.onclick=()=>{limit+=30;render()};
})();
