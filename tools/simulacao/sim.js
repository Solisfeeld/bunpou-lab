/* Simulador de uso real: dias virtuais, usando buildSession/startRun/submit/next/applyResult do próprio app. */
window.__sim=function(cfg){
  const rng=(()=>{let s=cfg.seed||1;return ()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};})();
  Math.random=rng;                                   /* determinístico e igual antes/depois */
  try{localStorage.clear();}catch(e){}
  S=hydrateProgress(null); S.cfg.sessionMin=cfg.min||30;
  if(cfg.setup) cfg.setup();
  const skill=gid=>(cfg.skill&&cfg.skill[gid]!=null)?cfg.skill[gid]:(cfg.base==null?0.8:cfg.base);
  const pres=[];                                     /* {day,id,gid,ok,run} */
  const runDup=[]; let runs=0;
  const dayRes=[];
  for(let day=0;day<cfg.days;day++){
    window.__fday=day;
    for(let k=0;k<(cfg.perDay||1);k++){
      S.lastSesAt=0;                                 /* novo período de estudo */
      const mode=typeof cfg.mode==='function'?cfg.mode(day):(cfg.mode||'sessao');
      if(mode==='sessao'){ S.cfg.sessionMin=cfg.min||30; startSession(); }
      else if(mode==='quick') startQuick(cfg.qmin||10);
      else if(mode==='mista') startMixed();
      else if(mode==='weak') startWeak();
      if(!V.run||V.view!=='run') continue;
      stopClock(); V.activeMs=0;
      runs++; const seenRun=new Set(); const keyRun=new Set();
      let guard=0;
      while(V.view==='run'&&V.run&&guard++<400){
        const it=cur(); if(!it) break;
        if(it.placeholder){ render(); continue; }
        const x=it.ex;
        if(seenRun.has(x.id)) runDup.push({day,id:x.id,kind:'id'});
        const tk=(window.__textKey?window.__textKey(x):x.id);
        if(keyRun.has(tk)&&!seenRun.has(x.id)) runDup.push({day,id:x.id,kind:'text'});
        seenRun.add(x.id); keyRun.add(tk);
        V.activeMs+=costOf(x)*1000;
        let okAll=true;
        if(x.t==='cloze'){ V.ans=x.bl.map(b=>{const g=rng()<skill(b.g); if(!g) okAll=false; return g?b.a:(b.a+1)%b.o.length;}); }
        else{
          const g0=primaryGids(x,it.gid)[0]; const good=rng()<skill(g0); okAll=good;
          if(x.t==='mc') V.ans=good?x.a:(x.a+1)%x.o.length;
          else if(x.t==='star') V.ans=x.ord[good?x.star:(x.star+1)%x.ord.length];
          else { okAll=true; V.ans=x.acc?x.acc[0]:''; }
        }
        const seenBefore=pres.some(q=>q.id===x.id);
        let unseenAvail=false; if(seenBefore){ const ids=new Set(pres.map(q=>q.id)); unseenAvail=poolFor([it.gid],{curricular:true}).some(e=>!ids.has(e.id)&&(x.t==='cloze'||e.t===x.t)); }
        pres.push({day,id:x.id,gid:it.gid,ok:okAll,run:runs,mode,rep:seenBefore,ru:unseenAvail,stage:it.stage});
        submit(); if(!V.graded) break;
        next();
      }
      if(V.view==='run'){ stopClock(); V.run=null; V.view='home'; }
    }
    if(cfg.snap&&cfg.snap.includes(day+1)){
      const el=practiceGrammar().map(g=>g.id);
      dayRes.push({day:day+1,fraco:el.filter(id=>stateOf(id)==='fraco').length,
        seenG:el.filter(id=>S.gp[id]&&S.gp[id].seen).length,uniq:new Set(pres.map(p=>p.id)).size});
    }
  }
  /* métricas */
  const elig=practiceGrammar().map(g=>g.id);
  const eligEx=new Set(poolFor(elig,{curricular:true}).map(x=>x.id));
  const cnt={}; pres.forEach(p=>cnt[p.id]=(cnt[p.id]||0)+1);
  const top=Object.entries(cnt).sort((a,b)=>b[1]-a[1]).slice(0,5);
  const byG={}; pres.forEach(p=>byG[p.gid]=(byG[p.gid]||0)+1);
  const gv=Object.values(byG).sort((a,b)=>b-a);
  const topG=Object.entries(byG).sort((a,b)=>b[1]-a[1]).slice(0,6);
  const share=n=>gv.slice(0,n).reduce((a,b)=>a+b,0)/pres.length;
  /* intervalo (em dias) entre apresentações consecutivas da MESMA atividade após um acerto */
  const lastOk={}; const gaps=[]; pres.forEach(p=>{ if(lastOk[p.id]!=null) gaps.push(p.day-lastOk[p.id]); if(p.ok) lastOk[p.id]=p.day; else delete lastOk[p.id]; });
  gaps.sort((a,b)=>a-b);
  const repeatsAfterOk=pres.filter((p,i)=>{return false;}).length;
  const fresh=pres.filter((p,i)=>pres.findIndex(q=>q.id===p.id)===i).length;
  const watch=(cfg.watch||[]).map(g=>[g,byG[g]||0]);
  const neverG=elig.filter(id=>!byG[id]&&poolFor([id],{curricular:true}).length).length;
  return {runs,items:pres.length,uniqueEx:Object.keys(cnt).length,eligibleEx:eligEx.size,
    distinctG:Object.keys(byG).length,eligibleG:elig.length,neverG,
    top5ex:top,maxEx:top.length?top[0][1]:0,top6G:topG,shareTop5G:+share(5).toFixed(3),shareTop10G:+share(10).toFixed(3),
    medianGapOk:gaps.length?gaps[gaps.length>>1]:null,repeatsOkSameDay:gaps.filter(g=>g===0).length,repeatsOkTotal:gaps.length,
    runDupId:runDup.filter(d=>d.kind==='id').length,runDupText:runDup.filter(d=>d.kind==='text').length,
    fracoEnd:elig.filter(id=>stateOf(id)==='fraco').length,watch,snaps:dayRes,
    perSession:+(pres.length/runs).toFixed(1),repeats:pres.filter(p=>p.rep).length,repeatWhileUnseen:pres.filter(p=>p.ru).length,
    rwuByStage:[0,1,2,3,4,-1].map(st=>pres.filter(p=>p.ru&&p.stage===st).length)};
};
window.__textKey=x=>{const n=s=>noRuby(jx(String(s||''),true)).replace(/<[^>]*>/g,'').replace(/[\s　、。「」『』（）()・:：！？!?,.]/g,'');
  if(x.t==='mc') return 'mc|'+n(x.p).replace(/^Escolhaaopçãoquecompletacorretamenteafrase/,'')+'|'+x.o.map(n).sort().join('/');
  if(x.t==='star') return 'st|'+n(x.pre)+'|'+x.tk.map(n).sort().join('/')+'|'+n(x.post);
  if(x.t==='cloze') return 'cz|'+n(x.tx).slice(0,60);
  return x.id;};
