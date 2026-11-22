(()=>{const R={};
 const weakG=['nagara','tari-tari','te-kara','toki'];
 const W=['nagara','tari-tari','node','kara-motivo','de-local','ni-aite'];
 R.A30=__sim({seed:11,days:30,base:0.75,watch:W,snap:[7,14,30]});
 R.B30=__sim({seed:12,days:30,base:0.95,watch:W,snap:[7,14,30]});
 const sk={};weakG.forEach(g=>sk[g]=0.3);
 R.C30=__sim({seed:13,days:30,base:0.85,skill:sk,watch:weakG.concat(['node','de-local']),snap:[7,14,30]});
 R.D=__sim({seed:14,days:44,base:0.75,watch:W,snap:[30,44]});  /* 30 dias de histórico + 14 medidos (snap) */
 R.E14=__sim({seed:15,days:14,base:0.8,setup:()=>{['basico','nnk','try','bunpro'].forEach(s=>S.cfg.src[s]=false);S.cfg.manual.provas=[1];},snap:[7,14]});
 /* F: 8 dias de erros nos pontos W, depois 22 dias acertando */
 const fsk={};W.forEach(g=>fsk[g]=0.15);
 R.F30=__sim({seed:16,days:30,base:0.95,setup:()=>{},skill:new Proxy(fsk,{get:(t,k)=>window.__fday<8?t[k]:(k in t?0.95:undefined)}),watch:W,snap:[8,14,30]});
 R.Q14=__sim({seed:17,days:14,base:0.85,mode:'quick',qmin:10,watch:W,snap:[14]});
 R.M14=__sim({seed:18,days:14,base:0.85,mode:'mista',watch:W,snap:[14]});
 R.K14=__sim({seed:19,days:14,base:0.85,mode:d=>d<7?'sessao':'weak',skill:sk,watch:weakG,snap:[7,14]});
 R.S15=__sim({seed:20,days:14,base:0.85,min:15,snap:[14]});
 R.S60=__sim({seed:21,days:14,base:0.85,min:60,snap:[14]});
 return R;})()
