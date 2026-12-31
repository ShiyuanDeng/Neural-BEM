/* The accumulated runtime under each half of the film, in the page and in full screen, and the table of every step.
   It follows the frame on screen and nothing else, so playing, pausing and seeking either way give the same numbers. */
const Runtime=(()=>{
const $=i=>document.getElementById(i),film=$('film'),box=$('box'),full=$('full');
const GHZ=RUNTIME.ghz||['0.4','0.6','0.8','1.0','1.2'],PER=RUNTIME.per||100,num=v=>(v/PER).toFixed(PER>100?3:2),sec=v=>num(v)+'\u00a0s',its=n=>`${n} iteration${n===1?'':'s'}`;
const NAME={warm:()=>`Warm-up, ${GHZ[0]}\u00a0GHz`,stage:i=>`Frequency ${i}, ${GHZ[i-1]}\u00a0GHz`,three:()=>'Fit with 3 links',choose:i=>`Choose pair ${i}`,pair:i=>`Fit with pair ${i}`};
const total=s=>s[2]+s[3];
let now=-1,poster=true,shown=null,most=1;

function strip({name,steps,preset,over}){
 const k=Math.min(now,steps.length-1),s=steps[k],was=steps[Math.max(0,k-1)],[what,i]=s,plus=sec(total(s)-total(was)),more=`+${its(s[4]-was[4])}`;
 const after=now>=steps.length?over||`Finished after ${GHZ.at(-1)} GHz. This clock has stopped.`:what==='start'?'Before the first iteration':what==='choose'?preset?`Pair ${i} is preset, nothing to choose`:`Pair ${i} chosen: +${plus}`:`${what==='pair'?`After the fit with pair ${i}`:what==='warm'?'After the warm-up':what==='three'?'After the fit with 3 links':`After frequency ${i}, ${GHZ[i-1]} GHz`}: +${plus}, ${more}`;
 const bar=steps.slice(1,k+1).map((v,j)=>{const a=total(steps[j]),b=total(v);return`<i class="${v[0]==='choose'?'choosing':'fitting'}" title="${NAME[v[0]](v[1])}: ${sec(b-a)}" style="left:${100*a/most}%;width:max(1px,calc(${100*(b-a)/most}% - 2px))"></i>`}).join('');
 return`<p class="sum"><b>${name}</b><span>Accumulated runtime</span><strong>${sec(total(s))}</strong><em>${its(s[4])}</em></p><div class="track">${bar}</div><p class="parts"><span><i class="fitting"></i>Fit ${sec(s[2])}</span><span><i class="choosing"></i>Choosing ${sec(s[3])}</span><span class="after">${after}</span></p>`}
function draw(){
 [...$('clocks').children].forEach((e,j)=>{e.innerHTML=strip(shown.sides[j])});
 for(const r of $('ledger').querySelectorAll('tr[data-k]'))r.classList.toggle('on',+r.dataset.k===Math.min(now,+r.dataset.last))}
function ledger({name,steps,preset,note}){
 const last=steps.length-1,end=steps[last];
 return`<div><h3>${name}</h3><table class="ledger"><thead><tr><th>Step</th><th>Fit</th><th>Choosing</th><th>Runtime so far</th><th>Iterations so far</th></tr></thead><tbody>${steps.map((s,k)=>k?`<tr data-k="${k}" data-last="${last}"><th>${preset&&s[0]==='choose'?`Pair ${s[1]} is preset`:NAME[s[0]](s[1])}</th><td>${s[0]==='choose'?'':num(s[2]-steps[k-1][2])}</td><td>${s[0]==='choose'?num(s[3]-steps[k-1][3]):''}</td><td>${num(total(s))}</td><td>${s[4]}</td></tr>`:'').join('')}</tbody><tfoot><tr><th>In all</th><td>${num(end[2])}</td><td>${num(end[3])}</td><td>${num(total(end))}</td><td>${end[4]}</td></tr></tfoot></table>${last<7?`<p class="soft">${note||'No later pairs. This fit chooses nothing, and its clock stops here.'}</p>`:''}</div>`}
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
