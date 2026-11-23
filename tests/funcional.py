"""Teste funcional do Bunpou Lab (navegador real, servidor local, SEM conta).

A camada Netlify Identity não existe no servidor local: login/sync não são
exercitados aqui — só a degradação graciosa (o app funciona sem ela). Nada
toca em conta real: o progresso vive no localStorage do navegador de teste.

Uso:
  python3 -m http.server 8765 --bind 127.0.0.1     # na raiz do projeto
  python tests/funcional.py [url] [saida.json]
Navegador: Chromium do Playwright, ou o executável em $BROWSER_PATH.
"""
import sys, json, os
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/index.html'
results = []
def check(name, cond, info=''):
    results.append((name, bool(cond), info))
    print(('PASS ' if cond else 'FAIL ') + name + (f'  [{info}]' if info else ''))

HELPERS = r"""
window.__T = {
  rnd(seed){ let s=seed>>>0; return ()=>{ s=(s*1664525+1013904223)>>>0; return s/4294967296; }; },
  right(x){
    if(x.t==='mc') return x.a;
    if(x.t==='star') return x.ord[x.star];
    if(x.t==='cloze') return x.bl.map(b=>b.a);
    if(x.t==='order'){
      const pool=ordTokens(x), target=x.acc[0].replace(/\s/g,''); const used=[]; let built='';
      for(let guard=0;guard<40&&built!==target;guard++){
        const i=pool.findIndex((t,k)=>!used.includes(k)&&target.startsWith(built+t));
        if(i<0) break; used.push(i); built+=pool[i];
      }
      return used;
    }
    return x.acc[0];
  },
  wrong(x){
    if(x.t==='mc') return (x.a+1)%x.o.length;
    if(x.t==='star'){ const r=x.ord[x.star]; return r===0?1:0; }
    if(x.t==='cloze') return x.bl.map(b=>(b.a+1)%b.o.length);
    if(x.t==='order') return [0];
    return 'ぬぬぬ';
  },
  play(seed,pOk,pIdk,guessEvery){
    const r=this.rnd(seed); const seen=[]; const types={}; let guard=0, guesses=0, errs=[];
    while(V.view==='run' && guard++<400){
      const it=cur(); if(!it) break;
      const x=it.ex; seen.push(x.id); types[x.t]=(types[x.t]||0)+1;
      const u=r();
      if(u<pIdk) dontKnow();
      else { V.ans = u<pIdk+pOk ? this.right(x) : this.wrong(x); submit(); }
      if(!V.graded){ errs.push('sem correção: '+x.id+' '+x.t); dontKnow(); }
      if(guessEvery && V.graded && V.graded.res==='ok' && canGuess(x) && (seen.length%guessEvery===0)){ markGuess(); guesses++; }
      next();
    }
    return {seen,types,guesses,errs,view:V.view,guard};
  }
};
"""

with sync_playwright() as p:
    exe = os.environ.get('BROWSER_PATH')
    b = p.chromium.launch(executable_path=exe, headless=True) if exe else p.chromium.launch(headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900})
    pg = ctx.new_page(); perr = []
    pg.on('pageerror', lambda e: perr.append(str(e)))
    pg.goto(BASE); pg.wait_for_timeout(900)
    pg.add_script_tag(content=HELPERS)

    # ---------- carga e home ----------
    check('home renderiza', pg.evaluate("V.view")=='home' and pg.locator('#h-home').count()==1)
    check('cabeçalho sem a navegação entre laboratórios', pg.locator('.topbar a[href*="katsuyou"], .topbar .labnav').count()==0)
    ln = pg.locator('a.tool-card').first
    check('cartão do Katsuyou na home abre em nova guia', ln.get_attribute('target')=='_blank' and 'noopener' in (ln.get_attribute('rel') or '') and ln.get_attribute('href')=='https://katsuyou-lab.netlify.app/')
    check('Mini JLPT ausente', 'Mini JLPT' not in pg.evaluate("document.body.innerText") and 'mini' not in pg.evaluate("Object.keys(window).filter(k=>/mini/i.test(k)).join(',')").lower())

    # ---------- sessões 15/30/45/60 ----------
    for i, m in enumerate([15, 30, 45, 60]):
        r = pg.evaluate(f"""()=>{{ setSessionMin({m}); startSession(); const n=V.run.items.length;
            const ids=V.run.items.filter(x=>x.ex).map(x=>x.ex.id); const dup=ids.length-new Set(ids).size;
            const res=__T.play({100+i},0.6,0.15,7); return {{n,dup,...res,ses:S.ses,hist:S.hist.length}}; }}""")
        dupSeen = len(r['seen']) - len(set(r['seen']))
        check(f'sessão {m} min: monta, joga até o fim e mostra resultado',
              r['view']=='results' and not r['errs'], f"{len(r['seen'])} atividades, tipos {r['types']}, chutes {r['guesses']}")
        check(f'sessão {m} min: nenhuma atividade repetida por ID', dupSeen==0 and r['dup']==0, f'dup={dupSeen}')
        pg.evaluate("go('home')")

    # ---------- tipos de atividade (ok / erro / não sei) ----------
    tcov = pg.evaluate("""()=>{ const out={}; for(const t of ['mc','star','cloze','order','fill']){
        const x=EX.find(e=>e.t===t&&!e.gen); if(!x){out[t]='ausente';continue;}
        const g=primaryGids(x)[0];
        const res=[];
        for(const mode of ['ok','bad','idk']){
          V.run={items:[{stage:1,ex:x,gid:g}],mode:'sessao'}; V.i=0;V.ans=null;V.graded=null;V.sessionLog=[];V.requeue=[];V.stageStarted={};V.stageVisited={};go('run');
          if(mode==='idk') dontKnow(); else { V.ans= mode==='ok'?__T.right(x):__T.wrong(x); submit(); }
          res.push(V.graded?V.graded.res:'nada');
        }
        out[t]=res.join('/'); } go('home'); return out; }""")
    for t, v in tcov.items():
        check(f'tipo {t}: acerto/erro/não sei corrigidos', v=='ok/bad/idk', v)

    # ---------- prática rápida, mista, pontos fracos, ponto, unidade, fonte ----------
    for label, js in [('prática rápida 5', 'startQuick(5)'), ('prática rápida 10', 'startQuick(10)'),
                      ('revisão mista', 'startMixed()'), ('pontos fracos', 'startWeak()'),
                      ('praticar ponto ながら', "startGpPractice('nagara')"),
                      ('praticar unidade', 'startUnitPractice(SRC_ORDER[2],3)'),
                      ('praticar fonte', 'startSourcePractice(SRC_ORDER[2])')]:
        r = pg.evaluate(f"()=>{{ {js}; if(V.view!=='run') return {{view:V.view}}; const res=__T.play(7,0.7,0.1,0); return res; }}")
        ok = r.get('view')=='results' and not r.get('errs')
        dup = len(r.get('seen', [])) - len(set(r.get('seen', [])))
        check(f'{label}: completa', ok, f"{len(r.get('seen',[]))} atividades, dup={dup}")
        pg.evaluate("go('home')")
    gid_ok = pg.evaluate("GMAP['nagara']?true:false")
    check('ponto ながら existe e é praticável', gid_ok and pg.evaluate("poolFor(['nagara']).length")>0, str(pg.evaluate("poolFor(['nagara']).length")))

    # ---------- tempo-alvo atingido: a questão aberta termina e a próxima é o resultado ----------
    alvo = pg.evaluate("""()=>{ startQuick(5); V.activeMs=5*60*1000+500; V.clockLast=Date.now();
        const x=cur().ex; V.ans=__T.right(x); submit(); const nx=V.graded&&V.graded.next; next();
        return {nx, view:V.view, saved:!!localStorage.getItem(runKey())}; }""")
    check('tempo-alvo atingido: depois da questão aberta vem o resultado', alvo['nx']=='results' and alvo['view']=='results' and not alvo['saved'], str(alvo))
    pg.evaluate("go('home')")

    # ---------- ferramentas da questão ----------
    pg.evaluate("""()=>{const x=EX.find(e=>e.t==='mc'&&!e.gen);V.run={items:[{stage:1,ex:x,gid:primaryGids(x)[0]},{stage:1,ex:EX[0],gid:'desu'}],mode:'sessao'};V.i=0;V.ans=null;V.graded=null;V.sessionLog=[];V.requeue=[];V.stageStarted={};V.stageVisited={};go('run');}""")
    pg.wait_for_timeout(200)
    tb = pg.locator('.tako-btn').bounding_box(); qc = pg.locator('.qcard').bounding_box()
    check('Takoboto acima do cartão, à direita', tb and qc and tb['y']+tb['height'] <= qc['y']+2 and tb['x']+tb['width'] > qc['x']+qc['width']*0.7, f'tako={tb} card={qc}')
    pg.click('.tako-btn'); pg.wait_for_timeout(350)
    check('Takoboto abre', pg.locator('#takobox.open').count()==1)
    pg.click('.tako-btn'); pg.wait_for_timeout(350)
    check('Takoboto fecha', pg.locator('#takobox.open').count()==0)
    cut = pg.evaluate("()=>{ toggleCut({preventDefault(){},stopPropagation(){}},'1'); const before=V.ans; pick(1); return {cut:cutOn('1'),blocked:V.ans===before}; }")
    check('tesoura elimina e bloqueia a alternativa', cut['cut'] and cut['blocked'])
    pg.evaluate("toggleCut({preventDefault(){},stopPropagation(){}},'1')")
    check('tesoura restaura', not pg.evaluate("cutOn('1')"))
    btns = pg.evaluate("()=>{ const c=document.querySelector('.qcard'); return {inCard:!!c.querySelector('button.btn-primary, .actions button'), tags:!!c.querySelector('.qtags, .tags, .chips, .q-tags')}; }")
    check('botões de resposta dentro do cartão', btns['inCard'])
    pg.evaluate("()=>{V.ans=cur().ex.a; submit();}")
    payload = pg.evaluate("chatPayload()")
    check('ChatGPT: texto sem furigana/markup', payload and '<' not in payload and 'rt' not in payload.split('QUESTÃO')[1][:5], payload[:120].replace('\n', ' | '))
    pg.evaluate("confirmQuit()"); pg.wait_for_timeout(250)
    check('modal de saída abre', pg.locator('#overlay.show').count()==1)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
    check('Esc fecha o modal sem sair', pg.locator('#overlay.show').count()==0 and pg.evaluate("V.view")=='run')
    pg.evaluate("confirmQuit()"); pg.wait_for_timeout(200); pg.click('#mOk'); pg.wait_for_timeout(200)
    check('confirmar sai para a home', pg.evaluate("V.view")=='home')

    # ---------- filtros de fonte ----------
    f = pg.evaluate("()=>{ const sid=SRC_ORDER[2]; const a=practiceGrammar().length; toggleSrc(sid); const b=practiceGrammar().length; toggleSrc(sid); const c=practiceGrammar().length; return {a,b,c}; }")
    check('desligar uma fonte reduz o conteúdo e religar restaura', f['b'] < f['a'] and f['c'] == f['a'], str(f))

    # ---------- dados: migração e idempotência ----------
    mig = pg.evaluate("""()=>{
      const legacy={cfg:JSON.parse(JSON.stringify(S.cfg)),ses:5,gp:{nagara:{seen:3,ok:2,bad:1,idk:0,last:1,due:7,iv:2}},conf:{},hist:[]};
      const a=hydrateProgress(JSON.parse(JSON.stringify(legacy)));
      const b=hydrateProgress(JSON.parse(JSON.stringify(a)));
      return {idem:JSON.stringify(a)===JSON.stringify(b), ex:JSON.stringify(a.ex), gp:a.gp.nagara.seen===3&&a.gp.nagara.ok===2};
    }""")
    check('migração preserva o histórico por ponto', mig['gp'])
    check('migração não inventa histórico por atividade', mig['ex']=='{}', mig['ex'])
    check('migração idempotente', mig['idem'])
    saved = pg.evaluate("()=>{ const k=Object.keys(localStorage).find(k=>/bunpou/.test(k)); return k?JSON.parse(localStorage.getItem(k)).ses:null; }")
    check('progresso salvo no localStorage', saved == pg.evaluate("S.ses"), f'ses={saved}')

    # ---------- SRS ----------
    srs = pg.evaluate("()=>{ const g='nagara'; const r=rec(g); return {due:r.due,iv:r.iv,ses:S.ses,state:stateOf(g),rh:(r.rh||[]).length}; }")
    check('SRS: ponto praticado tem vencimento futuro e histórico recente', srs['due'] is not None and srs['rh'] > 0, str(srs))

    check('sem erros de JavaScript na página', not [e for e in perr if 'netlify' not in e.lower() and 'resolve module' not in e], '; '.join(perr[:3]))
    b.close()

fails = [r for r in results if not r[1]]
print(f'\n{len(results)-len(fails)}/{len(results)} verificações passaram')
json.dump([{'name': n, 'ok': o, 'info': i} for n, o, i in results], open(sys.argv[2] if len(sys.argv) > 2 else '/dev/null', 'w'), ensure_ascii=False, indent=1)
sys.exit(1 if fails else 0)
