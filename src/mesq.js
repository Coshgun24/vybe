/* ---------- Məşq pleyeri ----------
 Real video qoymaq üçün: src/video/ qovluğuna <açar>.mp4 at (məs. squat.mp4) və build.py-ni işə sal.
 Videosu olmayan hərəkət animasiya ilə göstərilir.
 Pozalar: c çiyin, p çanaq, h əllər, f topuqlar, r ayağın bucağı. A və B son vəziyyətlər, M aralıq. */
const E={
jack:{n:'Tullanaraq əl-ayaq açma',t:'Yumşaq düş, dizlər azca bükülü qalsın.',m:'Bütün bədən, nəbz',hot:['thigh'],hi:1,front:1,D:1100,z:1.05,
 A:{c:[160,62],p:[160,106],h:[[134,112],[186,112]],f:[[152,174],[168,174]]},M:{c:[160,54],p:[160,98],h:[[100,58],[220,58]],f:[[141,164],[179,164]]},B:{c:[160,64],p:[160,108],h:[[140,18],[180,18]],f:[[130,174],[190,174]]}},
high:{n:'Dizləri yuxarı çəkmə',t:'Kürək düz, addımlar tez və yüngül.',m:'Bud, qarın, nəbz',hot:['thigh','core'],hi:1,D:850,z:1.15,
 A:{c:[162,62],p:[160,106],h:[[146,102],[192,80]],f:[[180,130],[156,174]],r:[20,0]},M:{c:[162,58],p:[160,102],h:[[166,106],[168,104]],f:[[164,166],[162,166]],r:[10,10]},B:{c:[162,62],p:[160,106],h:[[192,80],[146,102]],f:[[156,174],[180,130]],r:[0,20]}},
climb:{n:'Dağa dırmanma',t:'Çanağı qaldırma, qarın gərgin olsun.',m:'Qarın, çiyin, nəbz',hot:['core'],hi:1,D:1200,z:1.45,
 A:{c:[210,128],p:[168,143],h:[[214,176],[218,176]],f:[[180,164],[102,168]],r:[60,72]},M:{c:[210,128],p:[168,141],h:[[214,176],[218,176]],f:[[132,166],[128,166]],r:[66,66]},B:{c:[210,128],p:[168,143],h:[[214,176],[218,176]],f:[[102,168],[180,164]],r:[72,60]}},
squat:{n:'Çömbəlmə',t:'Topuqlar yerdə, dizlər ayaq ucunun istiqamətində.',m:'Bud, omba',hot:['thigh','glute'],D:3200,z:1.15,
 A:{c:[156,62],p:[156,106],h:[[164,110],[166,109]],f:[[154,174],[158,174]]},B:{c:[152,109],p:[128,146],h:[[200,106],[203,107]],f:[[154,174],[158,174]]}},
push:{n:'Yerdən qalxma',t:'Bədən bir xətt boyunca. Çətindirsə, dizdən və ya divardan et.',m:'Sinə, triseps',hot:['uparm','chest'],st:1,D:3000,z:1.45,
 A:{c:[210,128],p:[168,144],h:[[214,176],[218,176]],f:[[103,168],[107,168]],r:[72,72]},B:{c:[213,160],p:[169,164],h:[[214,176],[218,176]],f:[[103,168],[107,168]],r:[72,72]}},
lunge:{n:'Addım çömbəlmə',t:'Arxa dizi yerə yaxınlaşdır, gövdə düz. Hər tərəfə növbə ilə.',m:'Bud, omba',hot:['thigh','glute'],D:3200,z:1.15,
 A:{c:[160,66],p:[160,110],h:[[168,113],[170,112]],f:[[188,174],[130,169]],r:[0,42]},B:{c:[160,95],p:[160,139],h:[[168,142],[170,141]],f:[[188,174],[130,169]],r:[0,58]}},
plank:{n:'Plank',t:'Dirsəklər çiyinlərin altında, bərabər nəfəs al.',m:'Qarın, bel',hot:['core'],st:1,D:3600,hold:1,z:1.45,
 A:{c:[208,152],p:[165,158],h:[[231,177],[234,177]],f:[[97,168],[101,168]],r:[72,72]},B:{c:[208,151],p:[165,156],h:[[231,177],[234,177]],f:[[97,168],[101,168]],r:[72,72]}},
bridge:{n:'Çanaq qaldırma',t:'Yuxarıda 1 saniyə dayan, ombanı sıx.',m:'Omba, bud arxası',hot:['glute','thigh'],lie:1,D:3200,z:1.45,
 A:{c:[112,171],p:[156,171],h:[[158,177],[160,177]],f:[[198,174],[202,174]]},B:{c:[112,171],p:[149,147],h:[[158,177],[160,177]],f:[[198,174],[202,174]]}},
crunch:{n:'Qarın bükmə',t:'Boyunu dartma, kürəyi yarıya qədər qaldır.',m:'Qarın',hot:['core'],D:3000,z:1.45,
 A:{c:[114,171],p:[158,172],h:[[97,161],[99,160]],f:[[198,174],[202,174]]},B:{c:[123,146],p:[158,172],h:[[111,126],[113,125]],f:[[198,174],[202,174]]}},
press:{n:'Çiyin pressi',t:'Hantel və ya su butulkası ilə. Beli arxaya əymə.',m:'Çiyin, triseps',hot:['uparm'],db:1,front:1,D:3000,z:1.05,
 A:{c:[160,62],p:[160,106],h:[[130,50],[190,50]],f:[[148,174],[172,174]]},B:{c:[160,62],p:[160,106],h:[[144,17],[176,17]],f:[[148,174],[172,174]]}},
row:{n:'Əyilərək çəkmə',t:'Kürək düz, dirsəyi arxaya çək.',m:'Kürək, biseps',hot:['back','uparm'],db:1,D:2800,z:1.1,
 A:{c:[176,83],p:[141,110],h:[[178,131],[182,130]],f:[[158,174],[162,174]]},B:{c:[176,82],p:[141,110],h:[[158,112],[162,111]],f:[[158,174],[162,174]]}},
curl:{n:'Biseps bükmə',t:'Dirsəklər bədənə yapışıq qalsın.',m:'Biseps',hot:['uparm'],db:1,st:1,D:2800,z:1.15,
 A:{c:[156,62],p:[156,106],h:[[162,110],[165,109]],f:[[153,174],[159,174]]},M:{c:[156,62],p:[156,106],h:[[180,88],[183,87]],f:[[153,174],[159,174]]},B:{c:[156,62],p:[156,106],h:[[172,67],[175,67]],f:[[153,174],[159,174]]}}};
const PR={lose:['jack','squat','push','high','lunge','climb','crunch','plank'],keep:['jack','squat','push','lunge','row','bridge','plank'],gain:['squat','push','row','press','lunge','curl','bridge','plank']};
const VID=DB.videos||[],rm=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* Fiqur: elementlər bir dəfə yaradılır, sonra yalnız koordinatları dəyişir */
const UA=25,FA=25,TH=35.5,SH2=35;
const C={skin:'#dc9f7b',skin2:'#b97b5a',top:'#6a2ff0',top2:'#4513b5',leg:'#221a55',leg2:'#15103a',shoe:'#fff',shoe2:'#cfc8ea'};
const cap=(p,q,a,b)=>{const d=Math.hypot(q[0]-p[0],q[1]-p[1])||1,x=-(q[1]-p[1])/d,y=(q[0]-p[0])/d,f=v=>v.toFixed(1);
 return`M${f(p[0]+x*a)} ${f(p[1]+y*a)}L${f(q[0]+x*b)} ${f(q[1]+y*b)}A${b} ${b} 0 0 0 ${f(q[0]-x*b)} ${f(q[1]-y*b)}L${f(p[0]-x*a)} ${f(p[1]-y*a)}A${a} ${a} 0 0 0 ${f(p[0]+x*a)} ${f(p[1]+y*a)}Z`};
const mix=(p,q,k)=>[p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k];
const ik=(p,q,a,b,s)=>{let x=q[0]-p[0],y=q[1]-p[1],d=Math.hypot(x,y)||.1;x/=d;y/=d;d=Math.min(d,a+b-.05);const k=(a*a-b*b+d*d)/(2*d),h=Math.sqrt(Math.max(0,a*a-k*k))*s;return[[p[0]+x*k-y*h,p[1]+y*k+x*h],[p[0]+x*d,p[1]+y*d]]};
const NS='http://www.w3.org/2000/svg',fig=$('fig'),G3={};
fig.innerHTML=`<defs><linearGradient id="gW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#efe8ff"/><stop offset="1" stop-color="#d9caff"/></linearGradient><linearGradient id="gF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b79df2"/><stop offset="1" stop-color="#9a7ae6"/></linearGradient><linearGradient id="gL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".16"/></linearGradient></defs>
<rect width="320" height="200" fill="url(#gW)"/><circle cx="246" cy="58" r="44" fill="#fff" opacity=".5"/><path d="M0 168H320V200H0Z" fill="url(#gF)"/><path d="M44 174H276L300 193H20Z" fill="#ff9f0a"/><path d="M20 193H300V196H20Z" fill="#cf7a00"/><g id="fg"></g>`;
const mk=(n,a={},p=G3.g)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);p.append(e);return e};
G3.g=fig.querySelector('#fg');G3.sh=mk('ellipse',{ry:3.6,cy:181,fill:'#7a4300',opacity:.35});
const grp={};for(const k of['arm1','leg1','leg0','body','head','arm0'])grp[k]=mk('g');
const P1=(g,fill)=>mk('path',{fill},grp[g]);
const ARM=[0,1].map(i=>{const g='arm'+i,f=i;return{u:P1(g,f?C.skin2:C.skin),f:P1(g,f?C.skin2:C.skin),s:P1(g,f?C.top2:C.top),h:mk('circle',{r:4.3,fill:f?C.skin2:C.skin},grp[g]),hot:P1(g,'#ff7a00'),db:mk('path',{d:'M-9 0H9M-10 -5V5M10 -5V5M-13 -3V3M13 -3V3',stroke:f?'#2b2650':'#070a2b','stroke-width':3.6,'stroke-linecap':'round',fill:'none'},grp[g])}});
const LEG=[0,1].map(i=>{const g='leg'+i,f=i;return{a:P1(g,f?C.skin2:C.skin),s:P1(g,f?C.leg2:C.leg),t:P1(g,f?C.leg2:C.leg),hot:P1(g,'#ff7a00'),sh:mk('path',{d:'M-5.500 -4Q-7 6 -4 6H12Q15 6 13.500 2.500Q9 .5 4.500 -4Z',fill:f?C.shoe2:C.shoe,stroke:'#5518d8','stroke-width':1.4,'stroke-linejoin':'round'},grp[g])}});
const BODY={n:P1('body',C.skin2),hip:P1('body',C.leg),t:P1('body',C.top),hot:P1('body',''),l:null};BODY.hot.setAttribute('fill','#ff7a00');
const HEAD={s:mk('g',{},grp.head),f:mk('g',{},grp.head)};
HEAD.s.innerHTML=`<path d="M-8 6Q-10 -10 1 -11Q11 -11 10.500 -1L13 3.200L10.200 4.200Q10.500 10 4 11Q-4 12 -8 6Z" fill="${C.skin}"/><path d="M-9.500 6Q-15 -12 0 -14.500Q12 -15 11.500 -5Q5 -5.500 1.500 -8.500Q1 -2 -2.500 -1.500Q-4.500 6 -9.500 6Z" fill="#1a1230"/><circle cx="-2" cy="2" r="2.300" fill="${C.skin2}"/><circle cx="6.800" cy="-.8" r="1.200" fill="#1a1230"/><path d="M6 6.200Q8 7 9.800 6.200" stroke="#8d4a33" stroke-width="1.200" fill="none" stroke-linecap="round"/>`;
HEAD.f.innerHTML=`<path d="M-9.500 -2Q-9.500 11.500 0 12Q9.500 11.500 9.500 -2Q8 -12 0 -12Q-8 -12 -9.500 -2Z" fill="${C.skin}"/><path d="M-10.500 1Q-13 -14.500 0 -15Q13 -14.500 10.500 1Q9 -5 4 -8Q-3 -4 -8.500 -5Z" fill="#1a1230"/><circle cx="-3.800" cy="1" r="1.200" fill="#1a1230"/><circle cx="3.800" cy="1" r="1.200" fill="#1a1230"/><path d="M-3 6.500Q0 8.500 3 6.500" stroke="#8d4a33" stroke-width="1.200" fill="none" stroke-linecap="round"/>`;
const sm=x=>x*x*x*(x*(6*x-15)+10);
// 0→1→0: aşağı, qısa dayanma, yuxarı, qısa dayanma
const wave=(u,fast)=>{if(fast)return(1-Math.cos(u*2*Math.PI))/2;return u<.42?sm(u/.42):u<.52?1:u<.92?1-sm((u-.52)/.4):0};
function pose(e,t){const lp=(a,b,m)=>Array.isArray(a)?a.map((v,i)=>lp(v,b[i],m?.[i])):m==null?a+(b-a)*t:a*(2*(t-.5)*(t-1))+m*(4*t*(1-t))+b*(2*t*(t-.5));
 const o={};for(const k of['c','p','h','f'])o[k]=lp(e.A[k],e.B[k],e.M?.[k]);o.r=lp(e.A.r||[0,0],e.B.r||[0,0],e.M?(e.M.r||[0,0]):null);return o}
function draw(e,u){const q=pose(e,wave(u,!!e.M&&e.hi)),F=e.front,hot=k=>e.hot.includes(k),d=(el,v)=>el.setAttribute('d',v),on=(el,v,o)=>{el.setAttribute('opacity',v?o:0)};
 const z=e.z,cx=160,tx=cx-cx*z+(z>1.2?z*(160-(e.A.c[0]+e.A.f[1][0])/2):0);G3.g.setAttribute('transform',`translate(${tx.toFixed(1)} ${(181-181*z+(z>1.2?3:2)).toFixed(1)}) scale(${z})`);
 const glow=.3+.35*wave(u,1),D=Math.hypot(q.c[0]-q.p[0],q.c[1]-q.p[1])||1,ux=(q.c[0]-q.p[0])/D,uy=(q.c[1]-q.p[1])/D;
 const order=F?['leg1','leg0','body','head','arm1','arm0']:['arm1','leg1','leg0','body','head','arm0'];if(G3.o!==F){G3.o=F;order.forEach(k=>G3.g.append(grp[k]));[[ARM[1].u,'skin'],[ARM[1].f,'skin'],[ARM[1].h,'skin'],[ARM[1].s,'top'],[LEG[1].a,'skin'],[LEG[1].s,'leg'],[LEG[1].t,'leg'],[LEG[1].sh,'shoe']].forEach(([x,k])=>x.setAttribute('fill',C[k+(F?'':'2')]));HEAD.s.style.display=F?'none':'';HEAD.f.style.display=F?'':'none'}
 let lo=1e3,hi=-1e3;
 [0,1].forEach(i=>{const sd=i?1:-1,s0=F?[q.c[0]+13*sd,q.c[1]+4]:[q.c[0]-ux*2,q.c[1]-uy*2],h0=F?[q.p[0]+7*sd,q.p[1]+1]:q.p;
  const as=F?(q.h[i][1]>s0[1]?-sd:sd):1,[el,ha]=ik(s0,q.h[i],UA,FA,as),ln=F||e.st?Math.min(35,Math.hypot(q.f[i][0]-h0[0],q.f[i][1]-h0[1])/2+(F?.25:.05)):0,[kn,an]=ik(h0,q.f[i],ln||TH,ln||SH2,F?-sd:-1),A=ARM[i],L=LEG[i];
  d(A.u,cap(s0,el,5.6,4.7));d(A.f,cap(el,ha,4.7,3.3));d(A.s,cap(s0,mix(s0,el,.5),7,6.1));A.h.setAttribute('cx',ha[0]);A.h.setAttribute('cy',ha[1]);
  d(A.hot,cap(mix(s0,el,.25),mix(s0,el,.85),4.6,4));on(A.hot,hot('uparm'),i&&!F?0:glow);A.db.style.display=e.db?'':'none';A.db.setAttribute('transform',`translate(${ha[0]} ${ha[1]})`);
  d(L.t,cap(h0,kn,9,6.4));d(L.s,cap(kn,mix(kn,an,.8),6.4,4.2));d(L.a,cap(mix(kn,an,.6),an,4,3.4));d(L.hot,cap(mix(h0,kn,.3),mix(h0,kn,.8),6.4,5));on(L.hot,hot('thigh'),i&&!F?0:glow);
  L.sh.setAttribute('transform',`translate(${an[0]} ${an[1]}) ${F?`scale(${sd*.62} 1)`:`rotate(${q.r[i]})`}`);
  lo=Math.min(lo,an[0],ha[1]>165?ha[0]:an[0]);hi=Math.max(hi,an[0],ha[1]>165?ha[0]:an[0])});
 if(q.p[1]>150){lo=Math.min(lo,q.p[0],q.c[0]);hi=Math.max(hi,q.p[0],q.c[0])}
 G3.sh.setAttribute('cx',(lo+hi)/2+(F?0:3));G3.sh.setAttribute('rx',(hi-lo)/2+16);
 const wa=mix(q.c,q.p,.62),nk=mix(q.c,[q.c[0]+(e.lie?-1:ux)*8,q.c[1]+(e.lie?0:uy)*8],1),hx=e.lie?-1:ux,hy=e.lie?-.06:uy,hd=[q.c[0]+hx*20+(F?0:-hy*2),q.c[1]+hy*20+(F?0:hx*2)];
 if(F){const[x,y]=q.c,[a,b]=q.p;d(BODY.t,`M${x-15} ${y+3}Q${x-14} ${y-4} ${x} ${y-5}Q${x+14} ${y-4} ${x+15} ${y+3}L${a+11} ${b-14}L${a+12.5} ${b+2}H${a-12.5}L${a-11} ${b-14}Z`);d(BODY.hip,`M${a-12.5} ${b-1}H${a+12.5}L${a+15} ${b+11}H${a-15}Z`)}
 else{d(BODY.t,cap(q.c,wa,9.6,8.2)+cap(wa,mix(q.c,q.p,.95),8.2,8.8));d(BODY.hip,cap(mix(q.c,q.p,.9),q.p,8.8,9.6))}
 d(BODY.n,cap(q.c,nk,4.8,4.4));const fr=(k)=>[q.c[0]+(q.p[0]-q.c[0])*k-uy*(F?0:4),q.c[1]+(q.p[1]-q.c[1])*k+ux*(F?0:4)],bk=k=>[q.c[0]+(q.p[0]-q.c[0])*k+uy*4,q.c[1]+(q.p[1]-q.c[1])*k-ux*4];
 const hs=hot('core')?cap(fr(.5),fr(.85),4.4,4):hot('chest')?cap(fr(.05),fr(.35),4.8,4.4):hot('back')?cap(bk(.1),bk(.6),4.4,4):hot('glute')?cap(bk(1),bk(1.12),5.2,5):'';d(BODY.hot,hs);on(BODY.hot,hs,glow);
 const an=Math.atan2(hy,hx)*180/Math.PI+90;(F?HEAD.f:HEAD.s).setAttribute('transform',`translate(${hd[0].toFixed(1)} ${hd[1].toFixed(1)}) rotate(${an.toFixed(1)})`)}

/* Pleyer */
const PREP=5,WORK=40,REST=20,RREST=60,ROUNDS=3;
let prog=[],ex=0,round=1,run=0,left=0,len=1,phase='',last=0,clock=0,spd=1,snd=load('snd',1),reps=0,ac,lock,dirty=1;
const beep=(f=880,d=.12)=>{if(!snd)return;try{ac??=new(window.AudioContext||window.webkitAudioContext)();ac.resume?.();const o=ac.createOscillator(),g=ac.createGain();o.frequency.value=f;g.gain.setValueAtTime(.18,ac.currentTime);g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+d);o.connect(g).connect(ac.destination);o.start();o.stop(ac.currentTime+d)}catch{}};
const awake=async on=>{try{if(on)lock??=await navigator.wakeLock?.request('screen');else{await lock?.release();lock=null}}catch{lock=null}};
const I={prev:'M7 5v14M19 5L9 12l10 7z',next:'M17 5v14M5 5l10 7-10 7z',play:'M7 4l13 8-13 8z',pause:'M8 5v14M16 5v14'},ico=k=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${I[k]}"/></svg>`;
$('exB').innerHTML=ico('prev');$('exX').innerHTML=ico('next');
function setPhase(p,s){phase=p;left=len=s;if(p==='work'){clock=0;reps=0}dirty=1;drawX()}
function setProg(){const g=plan?.g||'keep';let l=PR[g];if(plan?.low||plan?.kid)l=l.filter(k=>!E[k].hi);if(prog.join()===l.join())return;prog=l;ex=0;round=1;run=0;awake(0);setPhase('',WORK)}
const TM=s=>{s=Math.max(0,Math.ceil(s));return s>59?Math.floor(s/60)+':'+String(s%60).padStart(2,'0'):String(s)};
function tick(){const e=E[prog[ex]],rest=phase==='rest'||phase==='prep';
 $('exC').textContent=phase==='work'?TM(left):'';$('exO').hidden=!rest;if(rest)$('exO2').textContent=TM(left);
 $('exR').textContent=phase==='work'&&!e.hold?reps+' təkrar':'';
 [...$('exS').children].forEach((x,i)=>x.firstChild.style.width=(i<ex||phase==='end'?100:i===ex&&phase==='work'?(1-left/len)*100:0)+'%')}
function drawX(){const k=prog[ex],e=E[k];$('exN').textContent=e.n;$('exM').textContent=e.m;$('exD').textContent=e.t;
 $('exP').innerHTML=ico(run?'pause':'play');$('exP').setAttribute('aria-label',run?'Dayandır':phase&&phase!=='end'?'Davam et':'Başla');
 $('exG').textContent=`Dövrə ${round}/${ROUNDS}`;$('exO1').textContent=phase==='rest'?'Fasilə':'Hazırlaş';$('exO3').textContent=e.n;
 $('exT').textContent=!phase?`${WORK} san iş, ${REST} san fasilə, ${ROUNDS} dövrə: təxminən ${Math.round(ROUNDS*prog.length*(WORK+REST)/60)+ROUNDS-1} dəq`:phase==='end'?'Əla! Məşq bitdi, 2–3 dəqiqə yavaş gəz və dartın.':!run?'Fasilə verilib':phase==='work'?`Hərəkət ${ex+1}/${prog.length}`:'Növbəti hərəkətə bax və hazırlaş';
 if($('exS').children.length!==prog.length)$('exS').innerHTML=prog.map(()=>'<span><i></i></span>').join('');
 $('exL').innerHTML=prog.map((x,i)=>`<button data-x="${i}" aria-pressed="${i===ex}"><span>${E[x].n}<br><span class="sm mut">${E[x].m}</span></span><span class="sm mut">${WORK} san</span></button>`).join('');
 const lg=load('log',[]),wk=lg.filter(d=>Date.now()-d<6048e5).length;$('exW').textContent=wk?`Son 7 gündə ${wk} məşq tamamlamısan.`:'';
 $('yt').href='https://www.youtube.com/results?search_query='+encodeURIComponent(tr(e.n)+' '+tr('hərəkəti necə edilir'));
 const v=$('exV'),has=VID.includes(k);if(has&&v.dataset.k!==k){v.dataset.k=k;v.src='video/'+k+'.mp4'}v.hidden=!has;fig.style.visibility=has?'hidden':'';if(has){v.playbackRate=spd;run||!rm?v.play().catch(()=>{}):v.pause()}else v.pause();
 tick()}
function step(){// cari mərhələ bitdi
 if(phase==='prep'||phase==='rest'){beep(1180,.3);return setPhase('work',WORK)}
 beep(620,.3);if(ex<prog.length-1){ex++;return setPhase('rest',REST)}
 if(round<ROUNDS){round++;ex=0;return setPhase('rest',RREST)}
 save('log',[...load('log',[]),Date.now()].slice(-200));run=0;ex=0;awake(0);setPhase('end',1)}
function loop(now){const dt=Math.min(1,(now-last)/1000);last=now;if($('v-forma').classList.contains('on')&&prog.length){const e=E[prog[ex]];
  if(run){const b=Math.ceil(left);left-=dt;if(left<=0)step();else{const c=Math.ceil(left);if(c!==b&&c<=3)beep(780,.08)}}
  const moving=run||(!phase||phase==='end')&&!rm;if(moving){clock+=dt*1000*spd;if(phase==='work')reps=Math.floor(clock/e.D)}
  if(run)tick();if((moving||dirty)&&!VID.includes(prog[ex])){draw(E[prog[ex]],clock%E[prog[ex]].D/E[prog[ex]].D);dirty=0}}
 requestAnimationFrame(loop)}
const stopEx=()=>{if(run){run=0;awake(0);drawX()}};
$('exP').onclick=()=>{if(run)return stopEx();run=1;awake(1);beep(980,.05);if(!phase||phase==='end'){round=1;setPhase('prep',PREP)}else drawX()};
const go=i=>{ex=(i+prog.length)%prog.length;clock=0;if(run)setPhase('prep',PREP);else setPhase('',WORK)};
$('exX').onclick=()=>go(ex+1);$('exB').onclick=()=>go(ex-1);
$('exV2').onclick=e=>{spd=spd===1?.5:1;e.currentTarget.setAttribute('aria-pressed',spd!==1);$('exV').playbackRate=spd};
const sB=()=>$('exA').setAttribute('aria-pressed',!!snd);$('exA').onclick=()=>{snd=snd?0:1;save('snd',snd);sB();beep()};sB();
const stage=$('stage'),fs=()=>document.fullscreenElement===stage||stage.classList.contains('full'),fB=()=>$('exF').setAttribute('aria-pressed',fs());
$('exF').onclick=async()=>{if(fs()){stage.classList.remove('full');if(document.fullscreenElement)await document.exitFullscreen()}else{try{await stage.requestFullscreen()}catch{stage.classList.add('full')}}fB()};
document.addEventListener('fullscreenchange',fB);document.addEventListener('keydown',e=>{if(e.key==='Escape'&&stage.classList.contains('full')){stage.classList.remove('full');fB()}});
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&run){lock=null;awake(1)}});
