"""Teste da sessão interrompida do Bunpou Lab (navegador real, SEM conta).

Usa um perfil persistente do navegador num diretório temporário: "fechar o
navegador" fecha de verdade o processo, e reabrir encontra o mesmo
localStorage — como acontece com o usuário.

Uso:
  python3 -m http.server 8765 --bind 127.0.0.1     # na raiz do projeto
  python tests/retomada.py [url]
Navegador: Chromium do Playwright, ou o executável em $BROWSER_PATH.
"""
import sys, os, json, tempfile, shutil
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/index.html'
results = []
def check(name, cond, info=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + (f'  [{info}]' if info else ''))

HELP = r"""
window.__R = {
  right(x){ if(x.t==='mc') return x.a; if(x.t==='star') return x.ord[x.star];
            if(x.t==='cloze') return x.bl.map(b=>b.a); return x.acc?x.acc[0]:0; },
  wrong(x){ if(x.t==='mc') return (x.a+1)%x.o.length; if(x.t==='star'){const r=x.ord[x.star];return r===0?1:0;}
            if(x.t==='cloze') return x.bl.map(b=>(b.a+1)%b.o.length); return 'ぬ'; },
  answer(ok){ const x=cur().ex; V.ans= ok?this.right(x):this.wrong(x); submit(); },
  ids(){ return V.run.items.map(o=>o.ex?o.ex.id:'(etapa5)'); },
  gp(){ return JSON.stringify(S.gp); },
  ex(){ return JSON.stringify(S.ex); },
  saved(){ const r=localStorage.getItem(runKey()); return r?JSON.parse(r):null; }
};
"""

exe = os.environ.get('BROWSER_PATH')
tmp = tempfile.mkdtemp(prefix='bl-retomada-')
try:
    with sync_playwright() as p:
        def open_browser():
            kw = dict(user_data_dir=tmp, headless=True, viewport={'width': 1100, 'height': 900})
            if exe: kw['executable_path'] = exe
            return p.chromium.launch_persistent_context(**kw)
        def page_in(ctx):
            pg = ctx.pages[0] if ctx.pages else ctx.new_page()
            pg.goto(URL); pg.wait_for_timeout(700); pg.add_script_tag(content=HELP)
            return pg
        def reopen(pg):
            pg.reload(); pg.wait_for_timeout(700); pg.add_script_tag(content=HELP)

        ctx = open_browser(); pg = page_in(ctx)
        pg.evaluate("()=>{ localStorage.clear(); }"); reopen(pg)

        # ---------- 1. sessão começa e é salva ----------
        pg.evaluate("()=>{ setSessionMin(30); startSession(); }")
        s0 = pg.evaluate("__R.saved()")
        check('ao iniciar, a sessão já está salva', s0 and s0['i'] == 0 and len(s0['run']['items']) > 5)
        ids0 = pg.evaluate("__R.ids()")
        # responde 3 (acerto, erro, acerto) e escolhe a 4ª sem responder + tesoura
        pg.evaluate("()=>{ __R.answer(true); next(); __R.answer(false); next(); __R.answer(true); next(); }")
        pg.wait_for_timeout(500)
        st = pg.evaluate("""()=>{ const x=cur().ex; let cut=null;
            if(x.t==='mc'){ const k=String((x.a+2)%x.o.length); toggleCut({preventDefault(){},stopPropagation(){}},k); cut=k; pick(x.a); }
            else if(x.t==='star'){ V.ans=x.ord[x.star]; render(); }
            else { V.ans=__R.right(x); render(); }
            return {i:V.i, ans:V.ans, cut, req:V.requeue.map(q=>q.ex.id), log:V.sessionLog.length}; }""")
        pg.wait_for_timeout(600)              # debounce da escolha
        gp_before = pg.evaluate("__R.gp()"); ex_before = pg.evaluate("__R.ex()")
        pg.evaluate("()=>{ V.activeMs=1395000; persistRun(); }")   # 23:15 estudados

        # ---------- 2. fechar e reabrir o navegador ----------
        ctx.close()
        ctx = open_browser(); pg = page_in(ctx)
        home = pg.evaluate("()=>({view:V.view, run:!!V.run, card:!!document.querySelector('.resume-card'), txt:(document.querySelector('.resume-card')||{}).innerText||''})")
        check('reabrir o navegador mostra "Continuar sessão anterior"', home['card'] and 'Continuar sessão anterior' in home['txt'], home['txt'].replace('\n', ' | '))
        check('a sessão antiga NÃO é retomada sozinha', home['view'] == 'home' and not home['run'])
        check('o cartão mostra respondidas, total e tempo', '3 de' in home['txt'] and '23:15' in home['txt'])
        # simula 3 dias fechado: o relógio não pode contar esse intervalo
        pg.evaluate("()=>{ const r=__R.saved(); r.savedAt-=3*86400000; localStorage.setItem(runKey(),JSON.stringify(r)); }")
        pg.evaluate("resumeSavedRun()"); pg.wait_for_timeout(300)
        rs = pg.evaluate("""()=>({view:V.view,i:V.i,ans:V.ans,cut:V.cut?[...V.cut.set]:null,ids:__R.ids(),
             req:V.requeue.map(q=>q.ex.id),log:V.sessionLog.length,clock:V.clock,gp:__R.gp(),ex:__R.ex(),
             sel:!!document.querySelector('.opt.sel'),cutDom:!!document.querySelector('.cut, .opt-cut, [data-cut="1"], .optwrap.cut')})""")
        check('retomar antes de responder: mesma questão e escolha', rs['view'] == 'run' and rs['i'] == st['i'] and json.dumps(rs['ans']) == json.dumps(st['ans']))
        check('alternativa eliminada com a tesoura preservada', st['cut'] is None or (rs['cut'] and st['cut'] in rs['cut']), f"{st['cut']} → {rs['cut']}")
        check('ordem das atividades preservada', rs['ids'][:len(ids0)] == ids0[:len(rs['ids'])] or rs['ids'][:st['i']+1] == ids0[:st['i']+1], f"{len(ids0)}→{len(rs['ids'])}")
        check('fila de revisão (erros) preservada', rs['req'] == st['req'], str(rs['req']))
        check('respostas já dadas continuam registradas', rs['log'] == st['log'])
        check('cronômetro continua de 23:15, sem contar os 3 dias', 1395 <= rs['clock'] <= 1400, f"{rs['clock']} s")
        check('retomar não reaplica o SRS nem o histórico da atividade', rs['gp'] == gp_before and rs['ex'] == ex_before)

        # ---------- 3. pausa quando a página fica oculta ----------
        pg.evaluate("""()=>{ window.__vis='hidden'; Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>window.__vis});
                         document.dispatchEvent(new Event('visibilitychange')); window.__a0=V.activeMs; }""")
        pg.wait_for_timeout(2500)
        hid = pg.evaluate("()=>{ clockPulse(); return V.activeMs-window.__a0; }")
        pg.evaluate("()=>{ window.__vis='visible'; document.dispatchEvent(new Event('visibilitychange')); window.__a1=V.activeMs; }")
        pg.wait_for_timeout(1200)
        vis = pg.evaluate("()=>{ clockPulse(); return V.activeMs-window.__a1; }")
        check('página oculta: o cronômetro pausa', hid < 100, f'{hid} ms em 2,5 s oculta')
        check('página visível de novo: o cronômetro volta a contar', 900 <= vis <= 1600, f'{vis} ms em 1,2 s')
        gap = pg.evaluate("()=>{ const a=V.activeMs; V.clockCounting=true; V.clockLast=Date.now()-600000; clockPulse(); return V.activeMs-a; }")
        check('sistema suspenso sem evento: no máximo 15 s creditados', gap <= 15000, f'{gap} ms de um intervalo de 10 min')
        check('ocultar a página grava a sessão na hora', pg.evaluate("__R.saved().activeMs") >= 1395000)

        # ---------- 4. retomar durante o feedback (atualizar a página) ----------
        pg.evaluate("()=>{ __R.answer(false); }")
        fb = pg.evaluate("()=>({i:V.i,res:V.graded&&V.graded.res,gp:__R.gp(),req:V.requeue.map(q=>q.ex.id),log:V.sessionLog.length})")
        reopen(pg)
        check('atualizar a página: não retoma sozinho', pg.evaluate("V.view") == 'home')
        pg.evaluate("resumeSavedRun()"); pg.wait_for_timeout(300)
        fb2 = pg.evaluate("()=>({i:V.i,res:V.graded&&V.graded.res,gp:__R.gp(),req:V.requeue.map(q=>q.ex.id),log:V.sessionLog.length,fbDom:!!document.querySelector('.fb')})")
        check('retomar durante o feedback: o mesmo feedback, sem responder de novo', fb2['i'] == fb['i'] and fb2['res'] == 'bad' and fb2['fbDom'])
        check('feedback retomado: SRS, log e fila iguais (sem dupla contagem)', fb2['gp'] == fb['gp'] and fb2['log'] == fb['log'] and fb2['req'] == fb['req'])
        g_before_next = pg.evaluate("()=>JSON.parse(__R.gp())")
        pg.evaluate("()=>{ next(); __R.answer(true); }")
        after = pg.evaluate("()=>({gp:JSON.parse(__R.gp()), gids:exGids(cur().ex), log:V.sessionLog.length})")
        changed = [g for g in set(list(after['gp'].keys()) + list(g_before_next.keys())) if after['gp'].get(g) != g_before_next.get(g)]
        check('depois de retomar, só a nova resposta altera o SRS', set(changed) <= set(after['gids']) and after['log'] == fb['log'] + 1, f'{changed}')

        # ---------- 5. retomar depois de responder (fechar a aba) ----------
        pg.close(); pg = ctx.new_page(); pg.goto(URL); pg.wait_for_timeout(700); pg.add_script_tag(content=HELP)
        check('fechar e reabrir a aba: cartão presente', pg.evaluate("!!document.querySelector('.resume-card')"))
        pg.evaluate("resumeSavedRun()")
        check('retomar depois de responder: feedback da última resposta', pg.evaluate("V.graded&&V.graded.res") == 'ok')

        # ---------- 6. duas abas ----------
        pg2 = ctx.new_page(); pg2.goto(URL); pg2.wait_for_timeout(700); pg2.add_script_tag(content=HELP)
        pg2.evaluate("resumeSavedRun()"); pg.wait_for_timeout(400)
        check('duas abas: a aba antiga larga a sessão quando outra a retoma', pg.evaluate("V.run===null&&V.view==='home'") and pg2.evaluate("V.view") == 'run')
        pg2.evaluate("()=>{ next(); __R.answer(true); }"); pg.wait_for_timeout(400)
        check('duas abas: a outra aba enxerga o progresso gravado (sem sobrescrever)', pg.evaluate("__R.gp()") == pg2.evaluate("__R.gp()"))
        pg.close(); pg = pg2

        # ---------- 7. iniciar outra prática com sessão salva ----------
        reopen(pg)
        pg.evaluate("startQuick(5)"); pg.wait_for_timeout(250)
        check('começar outra prática pede confirmação', pg.evaluate("document.getElementById('overlay').classList.contains('show')") and pg.evaluate("V.view") == 'home')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        check('cancelar mantém a sessão salva', pg.evaluate("!!__R.saved()"))

        # ---------- 8. descartar ----------
        hist0 = pg.evaluate("S.hist.length"); gp0 = pg.evaluate("__R.gp()")
        pg.evaluate("discardSavedRun()"); pg.wait_for_timeout(200)
        check('descartar pede confirmação', pg.evaluate("document.getElementById('overlay').classList.contains('show')"))
        pg.click('#mOk'); pg.wait_for_timeout(200)
        check('descartar remove a sessão salva e o cartão', pg.evaluate("!__R.saved()&&!document.querySelector('.resume-card')"))
        check('descartar não apaga respostas já registradas', pg.evaluate("__R.gp()") == gp0 and pg.evaluate("S.hist.length") == hist0)

        # ---------- 9. concluir normalmente uma sessão retomada ----------
        pg.evaluate("()=>{ startQuick(5); }"); pg.wait_for_timeout(200)
        pg.evaluate("()=>{ __R.answer(true); next(); __R.answer(false); }")
        reopen(pg); pg.evaluate("resumeSavedRun()")
        h1 = pg.evaluate("S.hist.length")
        pg.evaluate("()=>{ let g=0; while(V.view==='run'&&g++<200){ if(!V.graded) __R.answer(true); next(); } }")
        pg.wait_for_timeout(300)
        check('sessão retomada termina normalmente no resultado', pg.evaluate("V.view") == 'results')
        check('ao concluir, a sessão salva é removida', not pg.evaluate("__R.saved()"))
        check('a sessão concluída entra no histórico uma única vez', pg.evaluate("S.hist.length") == h1 + 1)

        # ---------- 10. encerrar explicitamente ----------
        pg.evaluate("()=>{ go('home'); startQuick(5); }"); pg.wait_for_timeout(200)
        pg.evaluate("()=>{ __R.answer(true); confirmQuit(); }"); pg.wait_for_timeout(200); pg.click('#mOk'); pg.wait_for_timeout(200)
        check('“Encerrar sessão” remove o estado de sessão interrompida', not pg.evaluate("__R.saved()") and pg.evaluate("V.view") == 'home')
        ctx.close()
finally:
    shutil.rmtree(tmp, ignore_errors=True)

fails = [n for n, ok in results if not ok]
print(f'\n{len(results)-len(fails)}/{len(results)} verificações passaram')
sys.exit(1 if fails else 0)
