import fs from 'node:fs/promises'
import {Presentation,PresentationFile} from '@oai/artifact-tool'
const D=JSON.parse(await fs.readFile('data.json','utf8')), A=D.star, p=Presentation.create({slideSize:{width:1280,height:720}})
const ink='#102E3A',teal='#007E73',orange='#BD4C34',muted='#405D65',light='#ECF4F2',white='#FFFFFF',mint='#72EBCA',coral='#FF916C',face='Liberation Sans'
const slide=(bg=white)=>{let s=p.slides.add(); s.background.fill=bg; return s}
const T=(s,name,str,x,y,w,h,size,bold=false,c=ink,align='left')=>{let a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});a.text=str;a.text.style={typeface:face,fontSize:size,bold,color:c,alignment:align,verticalAlignment:'middle',autoFit:'none',wrap:'square',insets:{top:0,right:0,bottom:0,left:0}};return a}
const head=(s,title,sub)=>{T(s,'Finding',title,56,35,1170,64,44,true);T(s,'Context',sub,58,108,1168,62,25,false,muted)}
const notes=(s,x,source='08_check_late_on_fresh_noise')=>{s.speakerNotes.text=x+'\n\nSource: docs/iterations/test_joint_inversion/'+source+'/results.md and tables.md. TG-002 simulations, 1 January 2027.'}
const pct=x=>(100*x).toFixed(2)+'%'
const mean=a=>a.reduce((x,y)=>x+y,0)/a.length
const loss=(arm,shape)=>mean(D[shape][arm].map(r=>r.E))
const cols=['fixed','late','adaptive']
const names=['All five pairs at once','Fixed pairs in stages','Adaptive positions']
const colors=[orange,'#315E9B',teal]
function outline(s,shape,idx,arm,x,y,w,color,bg=white,truth=ink){
 const pts=D[shape].target, fit=D[shape][arm][idx].xy
 const center=({star:[10,-12],c_shape:[-33,-17],hook:[16,-30],cross:[33,6]})[shape]
 const axis=v=>({visible:false,min:v-90,max:v+90,majorUnit:30,tickLabelPosition:'none',majorGridlines:null,minorGridlines:null,line:{fill:'none',width:0}})
 const series=(a,name,fill,width)=>({name,xValues:a.map(p=>p[0]),values:a.map(p=>p[1]),marker:{symbol:'none'},line:{fill,width,style:'solid'},fill})
 let ch=s.charts.add('scatter',{position:{left:x,top:y,width:w,height:w},hasLegend:false,chartFill:bg,plotAreaFill:bg,scatterOptions:{style:'line'},xAxis:axis(center[0]),yAxis:axis(center[1]),series:[series(pts,'Target (mm)',truth,bg===ink?5:2.5),series(fit,'Reconstruction (mm)',color,bg===ink?4:5)]})
 ch.hasLegend=false
}
function table(s,vals,widths,y,height,hi,fontsize=24){
 let tb=s.tables.add({rows:vals.length,columns:vals[0].length,left:58,top:y,width:widths.reduce((a,b)=>a+b),height,columnWidths:widths,values:vals})
 for(let r=0;r<vals.length;r++)for(let c=0;c<widths.length;c++){
 let v=tb.getCell(r,c);v.fill=r===0?ink:r===hi?'#DBF3EB':r%2?light:'#F7FAF9';v.text.style={typeface:face,fontSize:r===0?fontsize-2:fontsize,bold:r===0||c===0||r===hi,color:r===0?white:r===hi?'#006D62':ink,alignment:c?'center':'left',verticalAlignment:'middle'};v.margins={left:15,right:15,top:11,bottom:11}}
 return tb
}
{
let s=slide(ink)
T(s,'Study','Simulated inverse scattering',65,89,565,39,25,true,mint)
T(s,'Title','Recovering a star\nwith five sensor pairs',63,157,660,164,60,true,white)
T(s,'Takeaway','Adaptive placement cut mean star loss from 25.29% to 4.52% across four noise draws.',65,377,575,151,34,false,white)
outline(s,'star',2,'fixed',700,46,520,coral,ink,'#B4F4E6')
T(s,'Plot key','Target in mint, fixed reconstruction in coral',661,590,590,49,21,false,white,'center')
notes(s,'Can we recover a hidden boundary from a handful of scattered waves? Each link pairs a transmitter and receiver. The headline compares all five fixed links with adaptive placement across four new noise draws on one known star. The chart shows the fixed baseline on draw 4, where it struggled most. The other targets tell a different story.')
}
{
let s=slide()
head(s,'Three ways to use the same measurement budget','We estimate a hidden outline and its permittivity from waves scattered by a simulated target.')
table(s,[['Strategy','Which transmitter and receiver pairs supply the data?'],['All at once','The solver starts with all five fixed pairs.'],['In stages','It fits three fixed pairs first, then adds one at a time.'],['Adaptive positions','It uses the current fit to choose where to measure next.']],[335,829],196,262,-1,25)
T(s,'Limits','Each pair supplies five frequencies. Each method can use up to 25 complex readings and 0.927 seconds, including time spent choosing positions.',59,514,1150,136,30,true,teal)
notes(s,'The transmitter sends a wave and the receiver records the scattered field. We used real frequencies from 0.4 to 1.2 GHz with a transmitter and receiver on a 30 cm ring. All methods began from one centred circle. The adaptive strategy starts with three crossed links. Its starting locations differ from the uniform fixed layout. The time limit comes from the 90th percentile of fixed fits on eight development cases. Synthetic measurement generation and scoring are outside that clock.')
}
{
let s=slide()
head(s,'Both alternatives recovered the star’s outline','Draw 4 had the largest fixed error. Each colour shows a fit against the same dark target outline.')
cols.forEach((k,i)=>{
 const x=46+i*400
 T(s,'Policy '+k,names[i],x,188,388,46,27,true,colors[i],'center')
 outline(s,'star',2,k,x+26,238,336,colors[i])
 T(s,'Performance '+k,pct(A[k][2].E)+' loss',x,573,388,47,32,true,colors[i],'center')
 T(s,'Budget '+k,A[k][2].reads+' readings in '+A[k][2].seconds.toFixed(3)+' s',x,625,388,41,22,false,muted,'center')
})
notes(s,'This is draw 4, the largest fixed loss among the four new draws. All three use the same 0.927 second limit, up to 25 complex readings and five placements. The staged fit starts with three fixed links, fits the outline, then adds one link at a time. The adaptive method chooses positions from the current fit. Each curve uses 160 samples of its stored Fourier representation in millimetres. We did not align the results to the target. Raw source: results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/cbb1e156d68/block.json.')
}
{
let s=slide()
head(s,'The star improved on all four fresh noise draws','Shape loss measures the share of the combined area where the two outlines disagree. Lower is better.')
s.charts.add('bar',{position:{left:60,top:181,width:1160,height:370},categories:['Draw 2','Draw 3','Draw 4','Draw 5'],barOptions:{direction:'column',grouping:'clustered',gapWidth:75},series:cols.map((k,i)=>({name:names[i],fill:colors[i],values:A[k].map(r=>Number(r.E.toFixed(8)))})),hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:20,typeface:face,fill:ink}},xAxis:{textStyle:{fontSize:19,typeface:face,fill:ink},majorGridlines:null},yAxis:{min:0,max:.4,majorUnit:.1,numberFormatCode:'0%',textStyle:{fontSize:18,typeface:face,fill:muted},majorGridlines:{fill:'#DCE6E8',width:1,style:'solid'}},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.0%',textStyle:{fontSize:17,typeface:face,fill:ink}}})
T(s,'Boundary error','Adaptive positions cut the star’s 95th-percentile boundary error from 14.30 mm to 2.10 mm on average.',60,567,1160,94,30,true,teal)
notes(s,'We chose the staged schedule on two earlier noise draws and held it fixed for these four. It improved on the ordinary fixed baseline every time. Adaptive placement beat the staged fit on three draws. All four results concern the same simulated star. They test sensitivity to noise, not generalisation to new objects. Shape loss is one minus intersection over union.')
}
{
let s=slide()
head(s,'Fixed pairs in stages gave the lowest average loss','Four noise draws per target, with up to 25 readings and 0.927 seconds per run.')
const v=[['Mean shape loss','All at once','In stages','Adaptive positions']]
for (const [k,name] of [['star','Star'],['hook','Hook'],['cross','Cross'],['c_shape','C shape']])v.push([name,...cols.map(arm=>pct(loss(arm,k)))])
v.push(['Four-shape mean',...cols.map(arm=>pct(mean(Object.keys(D).map(name=>loss(arm,name)))))])
table(s,v,[295,265,260,344],194,326,5,25)
T(s,'Trade-off','Staging reduced average loss by 47.6% but took 50% longer than fitting all pairs at once. Almost all the gain came from the star.',59,553,1152,113,29,true,teal)
notes(s,'These three schedules make the main trade-off visible. The two other controls delayed the release of fine detail and averaged 7.78% and 11.62% loss. The latter failed on hook three times. For staging versus the ordinary fixed baseline, failures fell from 3 of 16 to 0 of 16 and mean online time rose from 0.516 to 0.774 seconds. Star adaptive loss was 4.52%, versus 6.79% for staged fixed links. Adaptive placement lost on the other three shapes on average.')
}
{
let s=slide()
head(s,'With six pairs, the star result depended on noise','Two further noise draws, with up to 30 readings and 1.007 seconds. The columns show shape loss.')
table(s,[['Six-pair method','Draw 6','Draw 7'],['All pairs at once','15.85%','14.92%'],['Fixed pairs in stages','2.57%','19.69%'],['Staged fit with finer detail added later','7.36%','3.51%'],['Adaptive positions','3.49%','4.63%']],[672,246,246],195,289,3,25)
T(s,'Reversal','With finer detail added later, the star improved on both draws. Hook loss rose from 4.24% to 5.76% on draw 6 versus all pairs at once.',60,535,1150,120,30,true,teal)
notes(s,'These two noise draws differ from the five-pair test. Compare methods within each draw. The staged schedule that worked at five pairs was unstable here. Across all four targets the staged fit with delayed detail averaged 4.64% loss. The 4.24% hook baseline refers to all pairs at once.','11_compare_at_six_links')
}
{
let s=slide(ink)
T(s,'Conclusion','What the five-pair result supports',64,57,1150,86,49,true,white)
T(s,'Effect','9.71% to 5.08%',63,191,1148,111,90,true,mint)
T(s,'Meaning','Mean shape loss fell when we introduced fixed pairs in stages. The star accounts for most of the improvement.',66,326,1090,118,34,false,white)
T(s,'Uncertainty','The 95% interval for the mean gain spans −0.08 to +13.88 percentage points. Four shapes leave the general benefit uncertain.',66,473,1110,92,25,false,'#CBE1E5')
T(s,'Decision','Staged fitting is a strong benchmark for tests on new shapes.',66,598,1150,66,29,true,mint)
notes(s,'Use staged fitting as the benchmark for future adaptive methods. The 95% interval resamples four objects after averaging noise draws. There is a repeatable star result, but the interval includes zero. The evidence here comes from simulations only. Measured replays need separate evaluation. No claim of a generally superior placement policy or joint feedback is warranted.')
}
const {applyPresentationChartFont}=await import(process.env.SKILL_DIR+'/container_tools/artifact_tool_utils.mjs'); for (const slide of p.slides.items) for(const c of slide.charts.items) applyPresentationChartFont(c,{fontFamily:face})
const pdf=await PresentationFile.exportPptx(p);await pdf.save('draft.pptx')
