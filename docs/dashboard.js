const metrics=['Unemployment rate','Employment rate','Participation rate','Population','Labour force','Employment','Unemployment'];
const names=['Unemployment','Employment','Participation'];
const months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const format=d=>d.length===4?d:months[Number(d.slice(5))-1]+' '+d.slice(0,4);
function windowLabel(d){
 if(d.length===4)return d;
 const m=Number(d.slice(5))-1;
 return months[(m+10)%12]+(m<2?' '+(Number(d.slice(0,4))-1):'')+' – '+format(d);
}
const prior=d=>String(+d.slice(0,4)-1)+d.slice(4);
const signed=x=>(x>0?'+':'')+x.toFixed(1)+' pp';
const count=x=>Math.round(x*1000).toLocaleString('en-CA');
function parseCSV(csv){
 const rows=csv.trim().split(/\r?\n/);
 if(rows.shift()!=='period,region,DGUID,source,VECTOR,metric,UOM,SCALAR_FACTOR,STATUS,SYMBOL,TERMINATED,estimate')throw Error('Schema changed');
 const data={};
 for(const line of rows){
  const cells=line.replace('"Windsor, Ontario"','Windsor CMA').split(',');
  const [date,region,,, ,metric,unit,scale,status,symbol,end,value]=cells;
  const m=metrics.indexOf(metric),r=['Windsor CMA','Ontario'].indexOf(region);
  if(cells.length!==12||!/^20\d\d(-(?:0[1-9]|1[0-2]))?$/.test(date)||m<0||r<0||unit!==(m<3?'Percent':'Persons in thousands')||scale!=='units'||status||symbol||end||!value||!Number.isFinite(+value)||+value<0||(m<3&&+value>100))throw Error('Invalid observation');
  const pair=data[date]??=[[],[]];
  if(pair[r][m]!==undefined)throw Error('Duplicate key');
  pair[r][m]=+value;
 }
 for(const pair of Object.values(data))for(const row of pair){
  if(!metrics.every((_,i)=>Number.isFinite(row[i])))throw Error('Incomplete estimates');
 }
 for(const length of [4,7]){
  const keys=Object.keys(data).filter(k=>k.length===length).sort();
  if(!keys.length||keys[0]!== (length===4?'2019':'2025-01'))throw Error('Missing baseline');
  const ordinal=k=>length===4?+k:+k.slice(0,4)*12+Number(k.slice(5));
  if(ordinal(keys.at(-1))-ordinal(keys[0])+1!==keys.length)throw Error('Period gap');
 }
 return data;
}
const el=id=>document.getElementById(id);
let data=snapshot, mode='rolling', metric=0, dates=[], shown=[], selected, active;
const dateSelect=el('date'),cursor=el('cursor'),plot=el('plot');
function choose(next,keep=false){
 mode=next;
 dates=Object.keys(data).filter(d=>d.length===(mode==='annual'?4:7)).sort();
 for(const m of ['rolling','annual'])el(m).setAttribute('aria-pressed',m===mode);
 el('periodLabel').textContent=mode==='annual'?'Year':'Ending month';
 dateSelect.replaceChildren(...dates.slice().reverse().map(d=>new Option(format(d),d)));
 if(keep&&dates.includes(selected))dateSelect.value=selected;
 render();
}
function render(){
 selected=dateSelect.value;
 const [w,o]=data[selected],prev=data[prior(selected)];
 shown=dates.filter(d=>d<=selected);
 active=shown.length-1;
 cursor.max=active;
 cursor.value=active;
 document.querySelectorAll('.metrics button').forEach((btn,i)=>{
  btn.setAttribute('aria-pressed',metric===i);
  btn.innerHTML=names[i]+'<strong>'+w[i].toFixed(1)+'%</strong><small>ON '+o[i].toFixed(1)+'% <b>'+signed(w[i]-o[i])+'</b></small>';
  btn.setAttribute('aria-label',metrics[i]+', Windsor CMA '+w[i].toFixed(1)+'%, Ontario '+o[i].toFixed(1)+'%, gap '+signed(w[i]-o[i]));
 });
 el('range').textContent=mode==='annual'?'Annual averages':'Seasonally adjusted · three-month averages';
 el('title').textContent=metrics[metric];
 el('period').textContent=windowLabel(selected);
 const gap=+(w[metric]-o[metric]).toFixed(1);
 const sentence=gap===0?'The two rates were equal.':'Windsor’s rate was '+Math.abs(gap).toFixed(1)+' percentage '+(Math.abs(gap)===1?'point':'points')+(gap>0?' above':' below')+' Ontario’s.';
 el('finding').textContent=windowLabel(selected)+' · '+sentence+(prev?' A year earlier, the Windsor–Ontario gap was '+signed(prev[0][metric]-prev[1][metric])+'.':'');
 const fmt=(v,i)=>i<3?v.toFixed(1)+'%':count(v);
 document.querySelector('tbody').innerHTML=metrics.map((name,i)=>{
  const diff=prev?w[i]-prev[0][i]:null;
  const change=prev?(i<3?signed(diff):(diff>0?'+':'')+count(diff)):'—';
  return '<tr><th scope="row">'+name+'</th><td>'+fmt(w[i],i)+'</td><td>'+fmt(o[i],i)+'</td><td>'+change+'</td></tr>';
 }).join('');
 el('report').hidden=false;
 draw();
}
function draw(){
 const width=Math.max(250,plot.clientWidth),left=44,right=width-18,top=20,bottom=width<550?193:218;
 const vals=shown.flatMap(d=>data[d].map(row=>row[metric]));
 const step=Math.max(.5,Math.ceil((Math.max(...vals)-Math.min(...vals))/4*2)/2);
 const low=Math.max(0,Math.floor(Math.min(...vals)/step)*step),high=Math.max(low+step*2,Math.ceil(Math.max(...vals)/step)*step);
 const x=i=>shown.length===1?(left+right)/2:left+i*(right-left)/(shown.length-1);
 const y=v=>bottom-(bottom-top)*(v-low)/(high-low);
 let svg='<svg role="img" aria-label="'+metrics[metric]+' from '+format(shown[0])+' through '+format(selected)+' for Windsor CMA and Ontario. Use the slider for exact values." viewBox="0 0 '+width+' '+(bottom+40)+'" font-size="12" fill="#48646e">';
 for(let v=low;v<=high;v+=step)svg+='<path stroke="#dae5e5" d="M'+left+' '+y(v)+'H'+right+'"/><text x="'+(left-7)+'" y="'+(y(v)+4)+'" text-anchor="end">'+v+'%</text>';
 const labels=Math.min(shown.length,Math.max(2,Math.floor((right-left)/88)+1));
 for(let j=0;j<labels;j++){
  const i=Math.round(j*(shown.length-1)/Math.max(1,labels-1));
  svg+='<text x="'+x(i)+'" y="'+(bottom+25)+'" text-anchor="'+(j===0?'start':j===labels-1?'end':'middle')+'">'+format(shown[i])+'</text>';
 }
 svg+='<path stroke="#859da4" stroke-dasharray="3 4" d="M'+x(active)+' '+top+'V'+bottom+'"/>';
 for(const r of [1,0]){
  const color=r?'#b35419':'#007972';
  const points=shown.map((d,i)=>x(i)+','+y(data[d][r][metric]));
  svg+='<polyline stroke="'+color+'" stroke-width="3" stroke-linejoin="round" fill="none" stroke-dasharray="'+(r?'7 4':'none')+'" points="'+points.join(' ')+'"/>';
  shown.forEach((d,i)=>{
   if(i!==active&&shown.length>14)return;
   svg+='<circle cx="'+x(i)+'" cy="'+y(data[d][r][metric])+'" r="'+(i===active?5:3)+'" fill="'+color+'" stroke="white" stroke-width="1.4"/>';
  });
 }
 plot.innerHTML=svg+'</svg>';
 const d=shown[active], [w,o]=data[d];
 el('readout').textContent=format(d)+' · Windsor '+w[metric].toFixed(1)+'% · Ontario '+o[metric].toFixed(1)+'%';
 cursor.setAttribute('aria-valuetext',el('readout').textContent);
 plot.onpointermove=plot.onclick=e=>{
  const i=Math.min(shown.length-1,Math.max(0,Math.round((e.clientX-plot.getBoundingClientRect().left-left)/(right-left)*(shown.length-1))));
  if(i!==active){active=i;cursor.value=i;draw()}
 };
}
function exportCSV(){
 const rows=[['period_end','area',...metrics.slice(0,3).map(m=>m+' (%)'),...metrics.slice(3).map(m=>m+' (people)')]];
 for(const d of shown)data[d].forEach((row,i)=>rows.push([d,i?'Ontario':'Windsor CMA',...row.map((v,j)=>j<3?v.toFixed(1):Math.round(v*1000))]));
 return rows.map(row=>row.join(',')).join('\r\n')+'\r\n';
}
el('download').onclick=()=>{
 const link=document.createElement('a');
 link.href=URL.createObjectURL(new Blob([exportCSV()],{type:'text/csv'}));
 link.download='windsor-'+mode+'-'+selected+'.csv';
 link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
};
for(const m of ['annual','rolling'])el(m).onclick=()=>choose(m);
names.forEach((_,i)=>{
 const b=document.createElement('button');
 b.onclick=()=>{metric=i;render()};
 document.querySelector('.metrics').append(b);
});
dateSelect.onchange=render;
el('reset').onclick=()=>choose(mode);
cursor.oninput=()=>{active=+cursor.value;draw()};
window.addEventListener('resize',draw);
for(const [px,py] of [[183,9],[408,32]])for(let i=-9;i<=9;i++){
 const x=px+i*12;
 el('cables').innerHTML+='<path d="M'+px+' '+(py+Math.abs(i)*2)+'L'+x+' '+(125-x*.021)+'"/>';
}
choose(mode);
const feed='https://raw.githubusercontent.com/michaelmhzou/windsor-ontario-labour-market-analysis/main/data/processed/observations.csv';
const statusLine=el('status');
statusLine.textContent='December 2026 snapshot · Checking for updates…';
fetch(feed,{cache:'no-cache',signal:AbortSignal.timeout(10000)}).then(response=>{
 if(!response.ok)throw Error('Feed unavailable');
 return response.text();
}).then(csv=>{
 const next=parseCSV(csv);
 if(Object.keys(snapshot).some(d=>!next[d]))throw Error('Missing periods');
 const keep=selected!==dates.at(-1);
 data=next;
 choose(mode,keep);
 statusLine.textContent='Windsor CMA rates · ON = Ontario · Gaps show Windsor minus Ontario in percentage points (pp). Select a rate to chart it.';
}).catch(()=>{
 statusLine.textContent='Update unavailable. Showing the December 2026 snapshot. ON = Ontario. Gaps are in percentage points. Select a rate to chart it.';
});