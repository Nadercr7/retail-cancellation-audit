from pathlib import Path
import json,csv,shutil
base=Path(__file__).parent
for bike in (False,):
    d=base
    def rows(name):
        with (d/name).open(encoding='utf8') as file:return list(csv.reader(file))[1:]
    datasets=[rows('predictions.csv')] if bike else [rows('monthly.csv'),rows('markets.csv')]
    title='Bike demand by hour' if bike else 'Retail cancellations'
    label='Capital Bikeshare   /   Oct – Dec 2012' if bike else 'Online Retail   /   Dec 2010 – Dec 2011'
    intro='Compare next-day forecasts with observed rentals. The model cut mean absolute error from 70.6 to 55.2 rides across 2,129 hours with a prior-week match.' if bike else 'January had the highest cancellation value among complete months in 2011. The December spike covers only nine days. Check the underlying credits before comparing it with a full month.'
    notes='Each forecast uses calendar fields and counts available at the end of the previous day. Gaps in the original records are omitted. A dash means the previous week had no matching hour.' if bike else 'Share divides cancelled value by gross sales in the same period or market. Credits may refer to earlier sales. The 2,517 lines outside the sales and cancellation rules are excluded from value totals.'
    source='H. Fanaee-T, Bike Sharing (2013)' if bike else 'D. Chen, Online Retail (2015)'
    doi='C5W894' if bike else 'C5BW33'
    file='predictions.csv' if bike else 'Audit.xlsx'
    html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>__TITLE__</title>
<style>
*{box-sizing:border-box}body{margin:0;background:var(--paper);font:17px/1.55 'Segoe UI',sans-serif;color:var(--ink);font-variant-numeric:tabular-nums}main{width:min(1080px,92%);margin:4vh auto}header,nav,.kpis,footer{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:16px}
header{border-bottom:2px solid;padding-bottom:16px;font-weight:650}a{color:inherit}h1{font-size:clamp(40px,6vw,74px);letter-spacing:-.05em;line-height:1;margin:42px 0 18px}
p{max-width:76ch}select,input,button{font:inherit;padding:10px 14px;border:1px solid #9ba6a4;border-radius:6px;background:white;color:inherit;cursor:pointer}
nav{margin:32px 0 18px}.kpis{padding:22px 0;border-block:1px solid #9ba6a4}.kpis b{display:block;font-size:clamp(22px,3vw,34px);letter-spacing:-.03em}
figure{margin:24px 0;padding:22px;background:white;border-radius:10px}figcaption{display:flex;gap:24px;flex-wrap:wrap;font-weight:600}svg{width:100%;display:block}table{width:100%;border-collapse:collapse;white-space:nowrap}th,td{padding:11px 12px;text-align:right;border-bottom:1px solid #acbaba}th:first-child,td:first-child{text-align:left}tr:hover{background:#ffffff98}footer{font-size:14px;margin:38px 0;padding-top:18px;border-top:1px solid}#scroll{overflow:auto}#notice{font-weight:600}small{font-size:15px}summary{cursor:pointer;padding:12px 0;font-weight:bold}@media(max-width:620px){figure{overflow:auto}svg{min-width:670px}.kpis div{width:45%}}
</style><body style="__PALETTE__"><main><header>__LABEL__<a download href="__FILE__">Download __FILE__ ↓</a></header><h1>__TITLE__</h1><p>__INTRO__</p>
<nav><label>__CONTROL__ <select id=period></select></label><label id=extra></label></nav><div class=kpis id=stats aria-live=polite></div><figure><figcaption id=key></figcaption><svg viewBox="0 0 960 300" role=img aria-label="__TITLE__"></svg><small id=notice></small></figure>
<details open><summary>View underlying figures</summary><div id=scroll><table></table></div></details><p>__NOTES__</p>
<footer><a href="https://doi.org/10.24432/__DOI__">__SOURCE__ · UCI</a><a href="https://creativecommons.org/licenses/by/4.0/">Adapted under CC BY 4.0</a></footer></main>
<script>
const sets=__DATA__,bike=sets.length===1,sel=document.querySelector('select'),extra=document.querySelector('#extra'),svg=document.querySelector('svg');
const opts=bike?[...new Set(sets[0].map(r=>r[0].slice(0,10)))]:['Month','Market'];
opts.forEach(t=>sel.add(new Option(t,t)));
extra.innerHTML=bike?'<input type=checkbox checked> Show prior week':'<input type=checkbox> Complete months only';
const fmt=n=>n.toLocaleString('en-GB',{maximumFractionDigits:1}),gbp=n=>'£'+fmt(Math.round(n));
function draw(){
 const month=sel.value==='Month',checked=extra.firstChild.checked;
 extra.hidden=!bike&&!month;
 const rows=bike?sets[0].filter(r=>r[0].startsWith(sel.value)):month?sets[0].filter(r=>!checked||r[0]!=='2011-12'):sets[1];
 const sum=i=>rows.reduce((s,r)=>s+Number(r[i]),0);
 const peak=rows.reduce((a,b)=>+a[2]>+b[2]?a:b);
 const numbers=bike?{'Observed rides':fmt(sum(1)),'Forecast rides':fmt(sum(2)),'Peak forecast':peak[0].slice(11,16),'Hourly MAE':fmt(rows.reduce((s,r)=>s+Math.abs(+r[4]),0)/rows.length)}:{'Gross sales':gbp(sum(2)),'Cancelled':gbp(sum(3)),'Share':fmt(100*sum(3)/sum(2))+'%','Review lines':fmt(sum(4))};
 document.querySelector('#stats').innerHTML=Object.entries(numbers).map(([k,v])=>'<div>'+k+'<b>'+v+'</b></div>').join('');
 const colors=['#04629b','#b94a16','#727887'],names=bike?['Actual','Forecast','Prior week'].slice(0,checked?3:2):['Cancelled value in GBP'];
 document.querySelector('#key').innerHTML=names.map((n,i)=>'<span style="color:'+colors[i]+'">'+n+'</span>').join('');
 const points=bike||month?rows:rows.slice(0,8);
 const max=bike?1000:Math.ceil(Math.max(...points.map(r=>+r[3]))/40000)*40000;
 const y=v=>260-232*v/max,x=i=>90+845*(i+.5)/(bike?24:points.length);
 let g='';
 for(let i=0;i<=4;i++){const v=max*i/4;g+='<path d="M85 '+y(v)+'H945" stroke="#d8e1e5"/><text x="78" y="'+(y(v)+5)+'" text-anchor="end">'+fmt(v)+'</text>'}
 points.forEach((r,i)=>{
 const h=bike?+r[0].slice(11,13):i,xx=x(h),label=bike?r[0].slice(11,16):month?r[0].slice(2):r[0].slice(0,10);
 if(!bike||h%3===0)g+='<text text-anchor="middle" x="'+xx+'" y="287">'+label+'</text>';
 if(!bike)g+='<rect x="'+(xx-21)+'" y="'+y(+r[3])+'" width="42" height="'+(260-y(+r[3]))+'" fill="'+(r[0]==='2011-12'?'#b94a16':'#246355')+'"><title>'+r[0]+' '+gbp(+r[3])+'</title></rect>';
 else names.forEach((n,j)=>{const v=r[j+1],prev=points[i-1];if(v==='')return;
 if(prev&&prev[j+1]!==''&&+prev[0].slice(11,13)===h-1)g+='<line x1="'+x(h-1)+'" x2="'+xx+'" y1="'+y(+prev[j+1])+'" y2="'+y(+v)+'" stroke="'+colors[j]+'" stroke-width="3" stroke-dasharray="'+['none','9 4','3 5'][j]+'"/>';
 g+='<circle cx="'+xx+'" cy="'+y(+v)+'" r="4" fill="'+colors[j]+'"><title>'+label+' '+n+' '+v+'</title></circle>'})
 });
 svg.innerHTML=g;
 document.querySelector('#notice').textContent=bike?rows.length+' recorded hours. Peak forecast of '+peak[2]+' rides at '+peak[0].slice(11,16)+'.':month?(checked?'Complete months only.':'Orange marks the partial month ending 9 December 2011.'):'Eight highest cancellation totals shown. Figures above cover all markets.';
 const cols=bike?['Hour','Actual','Forecast','Prior week','Error']: [sel.value,'Lines','Gross GBP','Cancelled GBP','Review lines','Net GBP','Share'];
 document.querySelector('table').innerHTML='<thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map((v,i)=>'<td>'+(i===0?(bike?v.slice(11,16):v):v===''?'–':!bike&&i===6?fmt(+v*100)+'%':!bike&&[2,3,5].includes(i)?Number(v).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2}):fmt(+v))+'</td>').join('')+'</tr>').join('')+'</tbody>';
}
sel.onchange=extra.onchange=draw;draw();
</script></body></html>"""
    for key,value in dict(TITLE=title,LABEL=label,FILE=file,INTRO=intro,NOTES=notes,SOURCE=source,DOI=doi,CONTROL='Service date' if bike else 'Group by',PALETTE='--ink:#102f49;--paper:#e9f2f7' if bike else '--ink:#183b32;--paper:#f7f6ee',DATA=json.dumps(datasets)).items():
        html=html.replace('__'+key+'__',value)
    (d/'index.html').write_text(html,encoding='utf8')
