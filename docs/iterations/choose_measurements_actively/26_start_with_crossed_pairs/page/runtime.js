// Written by experiments/choose_next_pair/show_runtime.py. Steps: name, index, then so far: 1/100 s fitting, 1/100 s choosing, iterations.
const RUNTIME={"films":{"mixed_star":{"at":[0.0,10.8333,13.4167,16.4167,19.4167,22.4167,25.4167,30.4167,36.4167,40.4167,46.4167,50.4167,56.4167],"sides":[{"name":"Paired","steps":[["start",0,0,0,0],["warm",0,8,0,4],["stage",1,8,0,4],["stage",2,10,0,7],["stage",3,30,0,59],["stage",4,43,0,92],["stage",5,91,0,169],["choose",4,91,21,169],["pair",4,109,21,205],["choose",5,109,44,205],["pair",5,111,44,205],["choose",6,111,65,205],["pair",6,114,65,205]]},{"name":"Mixed","steps":[["start",0,0,0,0],["warm",0,6,0,3],["stage",1,7,0,3],["stage",2,13,0,26],["stage",3,29,0,47],["stage",4,45,0,66],["stage",5,69,0,95],["choose",4,69,60,95],["pair",4,97,60,124],["choose",5,97,93,124],["pair",5,114,93,134],["choose",6,114,126,134],["pair",6,131,126,140]]}]},"mixed_c_shape":{"at":[0.0,10.8333,13.4167,16.4167,19.4167,22.4167,25.4167,30.4167,36.4167,40.4167,46.4167,50.4167,56.4167],"sides":[{"name":"Paired","steps":[["start",0,0,0,0],["warm",0,19,0,11],["stage",1,20,0,13],["stage",2,24,0,23],["stage",3,26,0,26],["stage",4,28,0,28],["stage",5,59,0,103],["choose",4,59,16,103],["pair",4,94,16,165],["choose",5,94,35,165],["pair",5,109,35,199],["choose",6,109,51,199],["pair",6,142,51,292]]},{"name":"Mixed","steps":[["start",0,0,0,0],["warm",0,15,0,9],["stage",1,16,0,15],["stage",2,22,0,28],["stage",3,24,0,31],["stage",4,25,0,31],["stage",5,47,0,76],["choose",4,47,23,76],["pair",4,67,23,117],["choose",5,67,57,117],["pair",5,80,57,138],["choose",6,80,132,138],["pair",6,140,132,196]]}]},"crossed_star":{"at":[0.0,10.8333,13.4167,16.4167,19.4167,22.4167,25.4167,30.4167,35.0,39.0417,43.625,47.625,52.2083],"sides":[{"name":"Paired","steps":[["start",0,0,0,0],["warm",0,8,0,4],["stage",1,8,0,4],["stage",2,10,0,7],["stage",3,30,0,59],["stage",4,43,0,92],["stage",5,91,0,169],["choose",4,91,21,169],["pair",4,109,21,205],["choose",5,109,44,205],["pair",5,111,44,205],["choose",6,111,65,205],["pair",6,114,65,205]]},{"name":"Crossed","steps":[["start",0,0,0,0],["warm",0,8,0,4],["stage",1,9,0,4],["stage",2,11,0,5],["stage",3,15,0,12],["stage",4,19,0,15],["stage",5,44,0,49],["choose",4,44,19,49],["pair",4,67,19,75],["choose",5,67,39,75],["pair",5,87,39,109],["choose",6,87,61,109],["pair",6,100,61,118]]}]},"crossed_c_shape":{"at":[0.0,10.8333,13.4167,16.4167,19.4167,22.4167,25.4167,30.4167,35.0,39.0417,43.625,47.625,52.2083],"sides":[{"name":"Paired","steps":[["start",0,0,0,0],["warm",0,19,0,11],["stage",1,20,0,13],["stage",2,24,0,23],["stage",3,26,0,26],["stage",4,28,0,28],["stage",5,59,0,103],["choose",4,59,16,103],["pair",4,94,16,165],["choose",5,94,35,165],["pair",5,109,35,199],["choose",6,109,51,199],["pair",6,142,51,292]]},{"name":"Crossed","steps":[["start",0,0,0,0],["warm",0,16,0,9],["stage",1,17,0,11],["stage",2,29,0,28],["stage",3,33,0,36],["stage",4,37,0,40],["stage",5,53,0,72],["choose",4,53,55,72],["pair",4,75,55,129],["choose",5,75,111,129],["pair",5,84,111,150],["choose",6,84,129,150],["pair",6,96,129,177]]}]}},"spare":0.017,"poster":31.9};
/* The accumulated runtime under each half of the film, in the page and in full screen, and the table of every step.
   It follows the frame on screen and nothing else, so playing, pausing and seeking either way give the same numbers. */
const Runtime=(()=>{
const $=i=>document.getElementById(i),film=$('film'),box=$('box'),full=$('full');
const GHZ=['0.4','0.6','0.8','1.0','1.2'],num=v=>(v/100).toFixed(2),sec=v=>num(v)+'\u00a0s',its=n=>`${n} iteration${n===1?'':'s'}`;
const NAME={warm:()=>'Warm-up, 0.4\u00a0GHz',stage:i=>`Frequency ${i}, ${GHZ[i-1]}\u00a0GHz`,choose:i=>`Choose pair ${i}`,pair:i=>`Fit with pair ${i}`};
const total=s=>s[2]+s[3];
let now=-1,poster=true,shown=null,most=1;

function strip({name,steps}){
 const k=Math.min(now,steps.length-1),s=steps[k],was=steps[Math.max(0,k-1)],[what,i]=s,plus=sec(total(s)-total(was)),more=`+${its(s[4]-was[4])}`;
 const after=now>=steps.length?'Finished after 1.2 GHz. This clock has stopped.':what==='start'?'Before the first iteration':what==='choose'?`Pair ${i} chosen: +${plus}`:`${what==='pair'?`After the fit with pair ${i}`:what==='warm'?'After the warm-up':`After frequency ${i}, ${GHZ[i-1]} GHz`}: +${plus}, ${more}`;
 const bar=steps.slice(1,k+1).map((v,j)=>{const a=total(steps[j]),b=total(v);return`<i class="${v[0]==='choose'?'choosing':'fitting'}" title="${NAME[v[0]](v[1])}: ${sec(b-a)}" style="left:${100*a/most}%;width:max(1px,calc(${100*(b-a)/most}% - 2px))"></i>`}).join('');
 return`<p class="sum"><b>${name}</b><span>Accumulated runtime</span><strong>${sec(total(s))}</strong><em>${its(s[4])}</em></p><div class="track">${bar}</div><p class="parts"><span><i class="fitting"></i>Fit ${sec(s[2])}</span><span><i class="choosing"></i>Choosing ${sec(s[3])}</span><span class="after">${after}</span></p>`}
function draw(){
 [...$('clocks').children].forEach((e,j)=>{e.innerHTML=strip(shown.sides[j])});
 for(const r of $('ledger').querySelectorAll('tr[data-k]'))r.classList.toggle('on',+r.dataset.k===Math.min(now,+r.dataset.last))}
function ledger({name,steps}){
 const last=steps.length-1,end=steps[last];
 return`<div><h3>${name}</h3><table class="ledger"><thead><tr><th>Step</th><th>Fit</th><th>Choosing</th><th>Runtime so far</th><th>Iterations so far</th></tr></thead><tbody>${steps.map((s,k)=>k?`<tr data-k="${k}" data-last="${last}"><th>${NAME[s[0]](s[1])}</th><td>${s[0]==='choose'?'':num(s[2]-steps[k-1][2])}</td><td>${s[0]==='choose'?num(s[3]-steps[k-1][3]):''}</td><td>${num(total(s))}</td><td>${s[4]}</td></tr>`:'').join('')}</tbody><tfoot><tr><th>In all</th><td>${num(end[2])}</td><td>${num(end[3])}</td><td>${num(total(end))}</td><td>${end[4]}</td></tr></tfoot></table>${last<7?'<p class="soft">No later pairs. This fit chooses nothing, and its clock stops here.</p>':''}</div>`}
function show(t){const k=Math.max(0,shown.at.findLastIndex(v=>(poster?RUNTIME.poster:t)>=v-.002));if(k!==now){now=k;draw()}}
/* key: which film. Until it plays or is moved, the player shows its poster, a frame from the first choice, and the clocks match that. */
function load(key,shape){
 shown=RUNTIME.films[key];poster=true;now=-1;most=Math.max(...shown.sides.map(s=>total(s.steps.at(-1))));
 $('clocks').innerHTML=shown.sides.map(s=>`<div role="group" aria-label="Accumulated runtime, ${s.name}"></div>`).join('');
 $('ledger').innerHTML=shown.sides.map(ledger).join('');$('ledgerof').textContent=`${shape}. The marked row is the step on screen. Times are in seconds. Fit and choosing are for that step alone.${RUNTIME.spare>=.005?` The last step of each fit includes its setup, at most ${RUNTIME.spare.toFixed(2)} s.`:''}`;
 show(0)}

for(const e of['play','seeking'])film.addEventListener(e,()=>{poster=false});
for(const e of['seeked','pause'])film.addEventListener(e,()=>{if(!poster)show(film.currentTime)});
if(film.requestVideoFrameCallback){let id=0;const watch=()=>{film.cancelVideoFrameCallback(id);id=film.requestVideoFrameCallback((_,m)=>{if(!poster)show(m.mediaTime);watch()})};film.addEventListener('loadeddata',watch);watch()}
else{const loop=()=>{show(film.currentTime);if(!film.paused)requestAnimationFrame(loop)};film.addEventListener('playing',loop)}

/* The whole box goes full screen, not the video alone, or the clocks would stay behind. Where a browser refuses, the box fills the page. */
const big=on=>{box.classList.toggle('big',on);full.textContent=on?'Exit full screen':'Full screen';document.documentElement.style.overflow=on?'hidden':''};
full.onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(box.classList.contains('big'))big(false);else if(box.requestFullscreen)box.requestFullscreen().catch(()=>big(true));else big(true)};
document.addEventListener('fullscreenchange',()=>big(document.fullscreenElement===box));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!document.fullscreenElement)big(false)});
return{load,sec,total,films:RUNTIME.films,later:RUNTIME.later}})();
