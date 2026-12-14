// This block is inserted in Posters.generate, before drawing or exporting the image.
  if(info.kind==='lineup'||info.kind==='report'){
   const field=el('teamName');
   const requested=(info.kind==='lineup'?field.value:String(state.teamName||'')).trim().slice(0,18);
   el('posterStatus').textContent=requested?'正在检测队名…':'正在生成海报…';
   try{
    const approved=await ShaperGame.approvedName(requested);
    if(token!==serial)return;
    if(info.kind==='lineup'&&field.value.trim()!==requested)throw Error('队名已变更，请重新生成。');
    info.approvedName=approved;
    if(info.kind==='lineup'){
     state.teamName=requested;
     persist();
     el('nameStatus').textContent=requested?'队名已通过检测并保存。':'已使用默认队名。';
    }
   }catch(error){
    if(token!==serial)return;
    el('posterStatus').textContent=error.message||'队名检测失败，请稍后重试。';
    const fallback=document.createElement('button');
    fallback.textContent='改用默认队名生成';
    fallback.onclick=()=>{
     el('clearTeamName').click();
     generate(info);
    };
    el('posterStatus').append(document.createElement('br'),fallback);
    return;
   }
  }
