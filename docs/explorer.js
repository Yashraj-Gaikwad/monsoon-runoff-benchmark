const $=id=>document.getElementById(id), names=['Observed','Persistence','GRU','GRU + penalty','Supply proxy'], colors=['#152738','#657985','#b64513','#0057ac','#477d49'],dash=['','3 5','9 4','','12 5 2 5']
const fmt=d=>new Date(d+'T12:00:00').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'})
const mae=(r,k)=>r.reduce((v,a)=>v+Math.abs(a[k]-a[1]),0)/r.length
const events=Object.entries(study.events).sort().map(([id,r])=>{
 const g=study.gauges.find(g=>id.startsWith(g.id)), start=fmt(r[0][0]),end=fmt(r.at(-1)[0])
 return {id,r,g,start,end,d:mae(r,4)-mae(r,3),peak:r.findIndex(a=>a[1]===Math.max(...r.map(x=>x[1])))}
})
const sel=$('event'), day=$('day')
let e, index, X, url
$('summary').innerHTML=Object.entries(study.metrics).map(([k,m])=>'<tr>'+[k,m.event_day_mae_mm.toFixed(2),m.observed_peak_day_mae_mm.toFixed(2),m.peak_timing_mae_days.toFixed(2),m.false_high_flow_days,m.missed_high_flow_days,m.proxy_exceedance_percent.toFixed(1)+'%'].map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')
events.forEach(({g,start,end,d},i)=>{
 sel.add(new Option(g.name+' · '+(start.slice(-8)===end.slice(-8)?start.split(' ')[0]:start.slice(0,-5))+'–'+end,i))
 const b=document.createElement('button')
 b.className='row'
 b.innerHTML=g.name+'<time>'+start+'</time><span><i style="background:'+(d<0?colors[3]:colors[2])+';left:'+Math.min(50,50+d*14)+'%;width:'+Math.abs(d)*14+'%"></i></span><b>'+(d>0?'+':'')+d.toFixed(2)+'</b>'
 b.onclick=()=>{choose(i);document.querySelector('section').scrollIntoView();sel.focus({preventScroll:true})}
 $('list').append(b)
})
$('keys').innerHTML=names.map((n,i)=>'<label style="--c:'+colors[i]+';color:'+colors[i]+'"><input type="checkbox" '+(i===4?'':'checked')+'>'+n+'</label>').join('')
const boxes=[...$('keys').querySelectorAll('input')]
boxes.forEach(b=>b.onchange=draw)
function choose(i){
 index=i;sel.selectedIndex=i;e=events[i]
 const {r,g,start,end,d,peak,id}=e
 $('prev').disabled=!i;$('next').disabled=i===events.length-1
 $('number').textContent='EVENT '+(i+1)+' / 18'
 $('station').textContent=g.name
 $('period').textContent=start+' – '+end+' · '+r.length+' days'
 $('score').innerHTML='<table><tr><th>Forecast</th><th>MAE¹</th><th>Above proxy</th></tr>'+[2,3,4].map(k=>'<tr><td>'+names[k-1]+'</td><td>'+mae(r,k).toFixed(2)+'</td><td>'+r.filter(a=>a[5]!=null&&a[k]>a[5]).length+' / '+r.filter(a=>a[5]!=null).length+'</td></tr>').join('')+'</table>'
 $('finding').textContent='The penalty '+(d<0?'lowered':'raised')+' event MAE by '+Math.abs(d).toFixed(2)+' mm/day. Observed runoff peaked at '+r[peak][1].toFixed(2)+' mm/day on '+fmt(r[peak][0])+'.'
 if(id==='15008_2018-08-06') $('finding').textContent+=' Three recorded zeros account for 74% of this drop in error. Their reliability is uncertain.'
 $('note').textContent='¹ Mean absolute error in mm/day. Above proxy counts days exceeding estimated water availability among comparable days. '+(r.some(a=>!a[1])?'Open circles mark archived zeros, which may be gauge dropouts.':'')
 day.max=r.length-1;day.value=peak
 if(url)URL.revokeObjectURL(url)
 $('csv').href=url=URL.createObjectURL(new Blob(['date,observed_mm_day,persistence_mm_day,gru_mm_day,penalty_mm_day,storage_proxy_bound_mm_day\n'+r.map(a=>a.join(',')).join('\n')],{type:'text/csv'}))
 $('csv').download=id+'.csv'
 Array.from($('list').children).forEach((b,j)=>b.setAttribute('aria-current',i===j))
 draw()
}
function draw(){
 const r=e.r,j=+day.value,w=Math.max(310,$('graph').clientWidth),h=w<500?270:320
 const max=Math.max(1,e.g.threshold_mm_day,...r.flatMap(a=>a.slice(1).filter((v,k)=>boxes[k].checked))),step=[.5,1,2,5,10,20,25,50,100,200,500,1000].find(s=>s*5>=max)||Math.ceil(max/5)
 X=i=>44+(w-74)*i/(r.length-1)
 const Y=v=>h-34-(h-76)*v/(5*step)
 let s='<svg role="img" aria-label="Daily runoff at '+e.g.name+'" viewBox="0 0 '+w+' '+h+'" font-size="12" fill="#46596b"><text x="3" y="22">mm/day</text>'
 for(let k=0;k<=5;k++)s+='<path stroke="#d8e0e8" d="M44 '+Y(step*k)+'H'+(w-30)+'"/><text text-anchor="end" x="36" y="'+(Y(step*k)+4)+'">'+step*k+'</text>'
 for(let k=0;k<=(w<500?3:5);k++){
 const i=Math.round(k*(r.length-1)/(w<500?3:5))
 s+='<text x="'+X(i)+'" y="'+(h-10)+'" text-anchor="middle">'+fmt(r[i][0]).slice(0,-5)+'</text>'
 }
 s+='<path stroke="#99acbd" d="M'+X(j)+' 35V'+(h-34)+'"/>'
 const ht=e.g.threshold_mm_day
 s+='<path stroke="#744698" stroke-dasharray="6 5" stroke-width="1.6" d="M44 '+Y(ht)+'H'+(w-30)+'"/><text x="'+(w-30)+'" y="22" text-anchor="end" fill="#744698">High flow ≥ '+ht.toFixed(2)+'</text>'
 for(const k of [4,1,2,3,0]){
 if(!boxes[k].checked)continue
 let path='',dots='',join=false
 r.forEach((a,i)=>{
 const v=a[k+1],zero=k===0&&v===0
 if(v==null){join=false;return}
 if(!zero)path+=(join?'L':'M')+X(i)+' '+Y(v)
 join=!zero
 if(k===0||j===i||k===4)dots+='<circle cx="'+X(i)+'" cy="'+Y(v)+'" r="'+(i===j?4:2.8)+'" stroke="'+colors[k]+'" fill="'+(zero?'white':colors[k])+'"/>'
 })
 s+='<path fill="none" stroke="'+colors[k]+'" stroke-width="2.4" stroke-dasharray="'+dash[k]+'" d="'+path+'"/>'+dots
 }
 $('graph').innerHTML=s+'</svg>'
 $('daily').innerHTML='<b>'+fmt(r[j][0])+'</b>'+names.map((n,k)=>boxes[k].checked?'<span style="color:'+colors[k]+'">'+n+' '+(r[j][k+1]?.toFixed(2)??'N/A')+'</span>':'').join('')
 day.setAttribute('aria-valuetext',fmt(r[j][0]))
}
$('graph').onclick=ev=>{day.value=Math.round((ev.clientX-$('graph').getBoundingClientRect().left-X(0))/(X(1)-X(0)));draw()}
day.oninput=draw
$('peak').onclick=()=>{day.value=e.peak;draw()}
sel.onchange=()=>choose(sel.selectedIndex)
$('prev').onclick=()=>choose(index-1)
$('next').onclick=()=>choose(index+1)
window.onresize=draw
choose(events.findIndex(e=>e.id==='15008_2018-08-06'))

// Transpose the desktop results on phones so every model stays visible.
const compact=document.createElement('table')
compact.className='compact'
compact.setAttribute('aria-label','Test results by forecast')
const metrics=['Event MAE (mm/day)','Peak-day MAE (mm/day)','Timing MAE (days)','False highs (days)','Missed highs (days)','Above proxy']
const models=Array.from($('summary').rows)
compact.innerHTML='<thead><tr><th>Metric</th><th>Persist.</th><th>GRU</th><th>GRU + penalty</th></tr></thead><tbody>'+metrics.map((name,i)=>'<tr><th scope=row>'+name+'</th>'+models.map(row=>'<td>'+row.cells[i+1].textContent+'</td>').join('')+'</tr>').join('')+'</tbody>'
document.querySelector('.scroll').after(compact)

const dg=study.diagnostics, ex=dg.experiments
function evidence(id,head,rows){
 const cell=(tag,v)=>'<'+tag+'>'+v+'</'+tag+'>'
 $(id).innerHTML='<table class="evidence"><thead><tr>'+head.map(v=>cell('th',v)).join('')+'</tr></thead><tbody>'+rows.map(([name,...values])=>'<tr class="'+(name===dg.selected?'chosen':'')+'"><th scope="row">'+name.replace('stores_','')+'</th>'+values.map(v=>cell('td',v)).join('')+'</tr>').join('')+'</tbody></table>'
}
const f=v=>v.toFixed(2)
evidence('checks',['Model','All-day MAE','Event bias','Hits / 35','Onsets / 18'],Object.entries(dg.original).map(([k,v],i)=>[names[i+1],v.all_mae.toFixed(3),f(v.event_bias),v.hits,v.first]))
$('checks').insertAdjacentHTML('beforeend','<p class="note">MAE and signed bias (forecast minus observation) in mm/day. Onsets count predicted highs on the first observed high day.</p>')
evidence('ablation',['Inputs','Weight','All MAE','Event MAE','Hits / 35'],['masked_0','masked_1','stores_0','stores_1'].map(k=>[k.startsWith('masked')?'Masked':'With stores',k.slice(-1),f(ex[k].all_mae),f(ex[k].event_mae),ex[k].hits]))
function change(x){return (x<0?'lowered':'raised')+' event MAE by '+f(Math.abs(x))}
$('storageText').textContent='Adding storage inputs '+change(ex.stores_0.event_mae-ex.masked_0.event_mae)+' mm/day at weight 0 and '+change(ex.stores_1.event_mae-ex.masked_1.event_mae)+' mm/day at weight 1. All MAEs are in mm/day.'
evidence('grid',['Weight','Valid. loss','Event MAE','Above proxy','Onsets / 18'],Object.entries(ex).filter(([k])=>k.startsWith('stores_')).map(([k,v])=>[k,v.validation.toFixed(5),f(v.event_mae),v.above_pct.toFixed(1)+'%',v.first]))
$('gridText').textContent='Validation selected weight '+dg.selected.split('_')[1]+'. The other test scores describe sensitivity. They were not used to choose the weight.'
evidence('gauges',['Gauge','Events','GRU MAE','With penalty','Obs. above'],Object.entries(dg.by_gauge).map(([k,v])=>[k,v.events+'/'+v.candidate,f(v.gru),f(v.penalty),(100*v.observed_above/v.days).toFixed(1)+'%']))
const more=document.createElement('details')
more.innerHTML='<summary>Detection, zero records and additional baselines</summary><div id="detect"></div><p>Precision counts hits among predicted highs. Recall counts hits among observed highs. The critical success index (CSI) divides hits by hits plus misses and false highs. These are day-level rates.</p><div id="extra"></div><p>Errors in mm/day. The linear fit uses past rainfall and flow. The matched one-thread controls compare the full training set with training windows containing only positive flow. We kept validation and test dates unchanged. This stress test may discard real zeros.</p><p>Changing fast/slow retention from 0.35/0.80 to 0.45/0.90 to 0.55/0.95 resulted in 525, 438 and 352 measured exceedances respectively. This check varied only the proxy.</p>'
$('experiments').append(more)
evidence('detect',['Model','Precision','Recall','CSI'],Object.values(dg.original).map((v,i)=>[names[i+1],...[v.precision,v.recall,v.csi].map(t=>(t*100).toFixed(1)+'%')]))
evidence('extra',['Control','All MAE','Event MAE','Onsets / 18'],Object.entries(dg.sensitivity).map(([k,v])=>[k.replace('positive_train_','Positive λ=').replace('reference_','Full λ='),f(v.all_mae),f(v.event_mae),v.first]))
$('gridText').insertAdjacentHTML('afterend','<p class="note">Rerun check: the original weight-one forecasts exceeded the proxy 411 times. The rerun had 412, due to a difference under 0.001 mm/day at Ayilam on 29 August 2018. The event explorer retains the original forecasts.</p>')
