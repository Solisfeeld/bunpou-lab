"""Auditoria de furigana do Bunpou Lab (navegador real, SEM conta).

Renderiza cada atividade praticável em quatro estados (antes de responder,
acerto, erro e "não sei") e todas as fichas de pontos gramaticais abertas, e
lista os trechos com kanji SEM furigana (fora de <ruby>/<rt>).

Uso:
  python3 -m http.server 8765 --bind 127.0.0.1     # na raiz do projeto
  python tools/auditoria-furigana.py [url]
Navegador: Chromium do Playwright, ou o executável em $BROWSER_PATH.
"""
import sys, os, json
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/index.html'
AUDIT = r"""()=>{
  const KC=/[一-鿿々]+/g, miss={}, where={};
  const scan=(root,tag)=>{ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let n;
    while((n=w.nextNode())){ let p=n.parentElement,skip=false;
      while(p&&p!==root.parentElement){ if(['RUBY','RT','SCRIPT','TEXTAREA'].includes(p.tagName)){skip=true;break;} p=p.parentElement; }
      if(skip) continue; const t=n.nodeValue; let m; KC.lastIndex=0;
      while((m=KC.exec(t))){ const k=m[0]; miss[k]=(miss[k]||0)+1;
        (where[k]=where[k]||new Set()).add(tag+':'+t.slice(Math.max(0,m.index-4),m.index+k.length+4)); } } };
  const S0=JSON.stringify(S);
  for(const x of EX.filter(isPracticable)){
    for(const st of ['pre','ok','bad','idk']){
      V.run={items:[{stage:-1,ex:x,gid:primaryGids(x)[0]},{stage:-1,ex:EX[0],gid:'desu'}],mode:'livre',estSec:1};
      V.runId=null;V.i=0;V.ans=null;V.graded=null;V.sessionLog=[];V.requeue=[];V.tako=null;V.view='run';
      if(st==='pre') render();
      else if(st==='idk') dontKnow();
      else { const g=st==='ok';
        V.ans= x.t==='mc'?(g?x.a:(x.a+1)%x.o.length) : x.t==='star'?x.ord[g?x.star:(x.star+1)%x.ord.length]
             : x.t==='cloze'?x.bl.map(b=>g?b.a:(b.a+1)%b.o.length) : (g?x.acc[0]:'ぬ');
        submit(); }
      const card=document.querySelector('.qcard'); if(card) scan(card,x.id+':'+st);
      S=JSON.parse(S0);
    }
  }
  V.run=null; V.view='home';
  const box=document.createElement('div'); document.body.appendChild(box);
  box.innerHTML=GRAMMAR.map(g=>gpCard(g,true)).join(''); scan(box,'ficha'); box.remove();
  S=JSON.parse(S0); render();
  const list=Object.entries(miss).sort((a,b)=>b[1]-a[1]).map(([k,v])=>k+' ×'+v+'  ex.: '+[...where[k]].slice(0,3).join(' | '));
  return {distinctRuns:Object.keys(miss).length, occurrences:Object.values(miss).reduce((a,b)=>a+b,0), list};
}"""
with sync_playwright() as p:
    exe = os.environ.get('BROWSER_PATH')
    b = p.chromium.launch(executable_path=exe, headless=True) if exe else p.chromium.launch(headless=True)
    pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(700)
    pg.evaluate("()=>localStorage.clear()"); pg.reload(); pg.wait_for_timeout(700)
    r = pg.evaluate(AUDIT)
    pg.evaluate("()=>localStorage.clear()")
    print(json.dumps(r, ensure_ascii=False, indent=1))
    errs = [e for e in errs if '@netlify/identity' not in e]
    if errs: print('erros:', errs[:3])
    b.close()
