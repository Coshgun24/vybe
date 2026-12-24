/* ---------- Dillər ----------
 Mətnlər kodda Azərbaycanca yazılır, tərcümələr data/tercume.csv-dədir (az;ru;en).
 {n} {m} {k} {j} rəqəm, {a} {b} {c} tərcümə olunan mətn, {r} olduğu kimi qalan ad yeridir. Tərcüməsi olmayan mətn Azərbaycanca qalır. */
const LANGS=['az','ru','en'],TR=/*LANG*/{};let lang=load('lang','az');if(!LANGS.includes(lang))lang='az';
let trC=new Map(),trP={};
function pats(){return trP[lang]??=Object.entries(TR[lang]||{}).filter(([k])=>/\{\w\}/.test(k)).sort((a,b)=>b[0].replace(/\{\w\}/g,'').length-a[0].replace(/\{\w\}/g,'').length).map(([k,v])=>{const g=[];return[RegExp('^'+k.replace(/[.*+?^$()|[\]\\]/g,'\\$&').replace(/\{(\w)\}/g,(_,x)=>{g.push(x);return'nmkj'.includes(x)?'([\\d.,:~–/-]+)':'([^]+?)'})+'$'),g,v]})}
const numL=s=>lang==='en'?s.replace(/(\d),(?=\d)/g,'$1.'):s;
function tr(s,deep=0){if(lang==='az'||!s)return s;const t=s.trim();if(!t)return s;if(!/[a-zəğıöşüç]/i.test(t))return numL(s);let r=trC.get(t);
 if(r===undefined){r=TR[lang]?.[t];
  if(r==null&&deep<4)for(const[x,g,v]of pats()){const m=t.match(x);if(m){r=v.replace(/\{(\w)\}/g,(_,c)=>{const w=m[g.indexOf(c)+1]??'';return'nmkj'.includes(c)?numL(w):c==='r'?w:tr(w,deep+1)});break}}
  if(r==null&&t.includes(', ')&&deep<4){const p=t.split(', '),q=p.map(x=>tr(x,deep+1));if(q.some((x,i)=>x!==p[i]))r=q.join(', ')}
  if(r==null){r=t;window.__miss?.add(t)}if(trC.size>9000)trC.clear();trC.set(t,r)}
 return s.replace(t,()=>r)}
const trN=new WeakMap(),ATT=['placeholder','aria-label','label'];
function trNode(n){if(n.nodeType===3){const p=n.parentElement;if(!p||/^(SCRIPT|STYLE|TEXTAREA)$/.test(p.tagName)||p.closest('[data-raw]'))return;const c=trN.get(n),o=c&&c[1]===n.data?c[0]:n.data,t=tr(o);if(t!==n.data){n.data=t}trN.set(n,[o,t]);return}
 if(n.nodeType!==1)return;const a=trN.get(n)||{};for(const k of ATT){const v=n.getAttribute(k);if(v==null)continue;const o=a[k]&&a[k][1]===v?a[k][0]:v,t=tr(o);a[k]=[o,t];if(t!==v)n.setAttribute(k,t)}trN.set(n,a);for(const c of n.childNodes)trNode(c)}
const trO=new MutationObserver(l=>{for(const m of l){if(m.type==='childList')m.addedNodes.forEach(trNode);else if(m.type==='characterData')trNode(m.target);else{const n=m.target,k=m.attributeName,v=n.getAttribute(k),a=trN.get(n)||{};if(v==null||a[k]?.[1]===v)continue;const t=tr(v);a[k]=[v,t];trN.set(n,a);if(t!==v)n.setAttribute(k,t)}}});
function setLang(l){lang=l;save('lang',l);trC.clear();trO.disconnect();document.documentElement.lang=l;trNode(document.body);if(l!=='az')trO.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:ATT});
 document.querySelectorAll('[data-lang]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.lang===l))}
