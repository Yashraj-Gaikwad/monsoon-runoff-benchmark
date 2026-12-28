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
 const max=Math.max(1,...r.flatMap(a=>a.slice(1).filter((v,k)=>boxes[k].checked))),step=[.5,1,2,5,10,20,25,50,100,200,500,1000].find(s=>s*5>=max)||Math.ceil(max/5)
 X=i=>44+(w-74)*i/(r.length-1)
 const Y=v=>h-34-(h-76)*v/(5*step)
 let s='<svg role="img" aria-label="Daily runoff at '+e.g.name+'" viewBox="0 0 '+w+' '+h+'" font-size="12" fill="#46596b"><text x="3" y="22">mm/day</text>'
 for(let k=0;k<=5;k++)s+='<path stroke="#d8e0e8" d="M44 '+Y(step*k)+'H'+(w-30)+'"/><text text-anchor="end" x="36" y="'+(Y(step*k)+4)+'">'+step*k+'</text>'
 for(let k=0;k<=(w<500?3:5);k++){
 const i=Math.round(k*(r.length-1)/(w<500?3:5))
 s+='<text x="'+X(i)+'" y="'+(h-10)+'" text-anchor="middle">'+fmt(r[i][0]).slice(0,-5)+'</text>'
 }
 s+='<path stroke="#99acbd" d="M'+X(j)+' 35V'+(h-34)+'"/>'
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
const metrics=['Event MAE (mm/day)','Peak MAE (mm/day)','Timing MAE (days)','False highs (days)','Missed highs (days)','Above proxy']
const models=Array.from(summary.rows)
compact.innerHTML='<thead><tr><th>Metric</th><th>Persist.</th><th>GRU</th><th>GRU + penalty</th></tr></thead><tbody>'+metrics.map((name,i)=>'<tr><th scope=row>'+name+'</th>'+models.map(row=>'<td>'+row.cells[i+1].textContent+'</td>').join('')+'</tr>').join('')+'</tbody>'
document.querySelector('.scroll').after(compact)
