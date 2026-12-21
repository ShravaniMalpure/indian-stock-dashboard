"""Exports: aggregate CSVs, PNG charts, and a self-contained static HTML dashboard (no external libraries/CDN)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from . import config as C

TEMPLATE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Simulated Indian-equity-style dashboard (educational)</title>
<style>
body{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:0;background:#f6f7f9;color:#1b1f24}
header{background:#7a1f1f;color:#fff;padding:10px 18px;font-weight:600}
main{max-width:1100px;margin:auto;padding:16px}
.ctl{display:flex;gap:16px;flex-wrap:wrap;align-items:end;background:#fff;padding:12px;border-radius:8px;border:1px solid #dde}
label{font-size:13px;display:flex;flex-direction:column;gap:3px}
.card{background:#fff;border:1px solid #dde;border-radius:8px;padding:10px;margin-top:14px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:14px}
.kpi{background:#fff;border:1px solid #dde;border-radius:8px;padding:10px}.kpi b{display:block;font-size:20px}
svg{width:100%;height:240px}.note{font-size:12px;color:#555}h3{margin:4px 0}
</style></head><body>
<header>SIMULATED DATA - fictional symbols, not real NSE/BSE prices. Educational only. Not investment advice.</header>
<main>
<p class="note">Data range: __START__ to __END__ (simulated, seed-generated). Past or simulated performance does not predict anything. No forecasts, buy/sell signals or return guarantees are made.</p>
<div class="ctl"><label>Symbol<select id="sym"></select></label>
<label>From<input type="date" id="from"></label><label>To<input type="date" id="to"></label></div>
<div class="kpis" id="kpis"></div>
<div class="card"><h3>Close price with 20- and 50-day simple moving averages</h3><svg id="c1"></svg></div>
<div class="card"><h3>Cumulative return since start of selected range (%)</h3><svg id="c2"></svg></div>
<div class="card"><h3>Drawdown from running peak within selected range (%)</h3><svg id="c3"></svg></div>
<div class="card"><h3>30-day rolling annualised volatility (%, daily std x sqrt(252))</h3><svg id="c4"></svg></div>
<div class="card"><h3>Volume and 50-day average volume</h3><svg id="c5"></svg></div>
<p class="note">Rolling windows are computed on the full history and then sliced, so they use only past data (no look-ahead). Prices are simulated and unadjusted: real data would need split/bonus/dividend adjustment before computing returns.</p>
</main>
<script>
const DATA=__DATA__;const TD=252;
const sel=document.getElementById('sym'),f=document.getElementById('from'),t=document.getElementById('to');
Object.keys(DATA).forEach(s=>sel.add(new Option(s+' ('+DATA[s].sector+')',s)));
function roll(a,w,fn){return a.map((_,i)=>i+1<w?null:fn(a.slice(i+1-w,i+1)))}
const mean=x=>x.reduce((p,c)=>p+c,0)/x.length;
const sd=x=>{const m=mean(x);return Math.sqrt(x.reduce((p,c)=>p+(c-m)**2,0)/(x.length-1))};
function compute(s){const d=DATA[s],c=d.close,ret=c.map((v,i)=>i?v/c[i-1]-1:null);
 const rr=ret.map((v,i)=>i+1<31?null:sd(ret.slice(i-29,i+1))*Math.sqrt(TD)*100);
 return{date:d.date,close:c,volume:d.volume,sma20:roll(c,20,mean),sma50:roll(c,50,mean),vol:rr,vavg:roll(d.volume,50,mean)}}
function line(id,dates,series,colors,fmt){const svg=document.getElementById(id);const W=1000,H=240,L=55,B=22,T=8;
 let all=[];series.forEach(s=>s.forEach(v=>{if(v!=null&&isFinite(v))all.push(v)}));
 if(!all.length){svg.innerHTML='';return}
 let mn=Math.min(...all),mx=Math.max(...all);if(mn===mx){mn-=1;mx+=1}
 const n=dates.length,x=i=>L+(W-L-8)*i/Math.max(n-1,1),y=v=>T+(H-T-B)*(1-(v-mn)/(mx-mn));
 let h=`<rect width="${W}" height="${H}" fill="#fff"/>`;
 for(let k=0;k<=4;k++){const v=mn+(mx-mn)*k/4;h+=`<line x1="${L}" x2="${W-8}" y1="${y(v)}" y2="${y(v)}" stroke="#eee"/><text x="${L-4}" y="${y(v)+4}" text-anchor="end" font-size="11" fill="#555">${fmt(v)}</text>`}
 h+=`<text x="${L}" y="${H-5}" font-size="11" fill="#555">${dates[0]}</text><text x="${W-8}" y="${H-5}" text-anchor="end" font-size="11" fill="#555">${dates[n-1]}</text>`;
 series.forEach((s,k)=>{let p='',pen=false;s.forEach((v,i)=>{if(v==null||!isFinite(v)){pen=false;return}p+=(pen?'L':'M')+x(i).toFixed(1)+' '+y(v).toFixed(1);pen=true});h+=`<path d="${p}" fill="none" stroke="${colors[k]}" stroke-width="1.6"/>`});
 svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.innerHTML=h}
function render(){const s=sel.value,m=compute(s);let lo=0,hi=m.date.length-1;
 if(f.value){lo=m.date.findIndex(d=>d>=f.value);if(lo<0)lo=hi}
 if(t.value){let k=-1;m.date.forEach((d,i)=>{if(d<=t.value)k=i});hi=k<0?0:k}
 if(hi<lo)hi=lo;const sl=a=>a.slice(lo,hi+1),dates=sl(m.date),c=sl(m.close);
 const cum=c.map(v=>(v/c[0]-1)*100);let pk=-Infinity;const dd=c.map(v=>{pk=Math.max(pk,v);return(v/pk-1)*100});
 const r=c.map((v,i)=>i?v/c[i-1]-1:null).filter(v=>v!=null);
 const vol=r.length>1?sd(r)*Math.sqrt(TD)*100:NaN;
 document.getElementById('kpis').innerHTML=[['Trading days',dates.length],['Total return',cum[cum.length-1].toFixed(1)+'%'],
 ['Annualised volatility',isFinite(vol)?vol.toFixed(1)+'%':'n/a'],['Max drawdown',Math.min(...dd).toFixed(1)+'%'],
 ['Avg daily volume',Math.round(mean(sl(m.volume))).toLocaleString()]].map(a=>`<div class="kpi">${a[0]}<b>${a[1]}</b></div>`).join('');
 const p0=v=>v.toFixed(0),p1=v=>v.toFixed(1);
 line('c1',dates,[c,sl(m.sma20),sl(m.sma50)],['#1f4e8c','#d98200','#2a8f4a'],p0);
 line('c2',dates,[cum],['#1f4e8c'],p1);line('c3',dates,[dd],['#b02a2a'],p1);
 line('c4',dates,[sl(m.vol)],['#6b3fa0'],p1);
 line('c5',dates,[sl(m.volume),sl(m.vavg)],['#9aa7b8','#1b1f24'],v=>(v/1e6).toFixed(1)+'M')}
sel.onchange=()=>{const d=DATA[sel.value].date;f.value=d[0];t.value=d[d.length-1];render()};
f.onchange=t.onchange=render;sel.onchange();
</script></body></html>"""


def export(m, summary, outdir=C.REPORT_DIR):
    outdir.mkdir(parents=True, exist_ok=True)
    C.FIG_DIR.mkdir(parents=True, exist_ok=True)
    C.DATA_DIR.mkdir(parents=True, exist_ok=True)
    summary.to_csv(outdir / "summary_by_symbol.csv", index=False, float_format="%.6f")
    cols = ["date", "symbol", "close", "daily_return", "sma_20", "sma_50", "volatility_ann", "cum_return", "drawdown", "volume_ratio"]
    m[cols].to_csv(outdir / "metrics_daily.csv", index=False, float_format="%.6f")
    label = "SIMULATED DATA - not real NSE/BSE prices; educational only"
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for s, g in m.groupby("symbol"):
        ax.plot(g["date"], g["cum_return"] * 100, label=s, lw=1.2)
    ax.set(title="Cumulative return since first day (%)\n" + label, ylabel="%"); ax.legend(); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(C.FIG_DIR / "01_cumulative_return.png", dpi=110); plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for s, g in m.groupby("symbol"):
        ax.plot(g["date"], g["drawdown"] * 100, label=s, lw=1.0)
    ax.set(title="Drawdown from running peak (%)\n" + label, ylabel="%"); ax.legend(); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(C.FIG_DIR / "02_drawdown.png", dpi=110); plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for s, g in m.groupby("symbol"):
        ax.plot(g["date"], g["volatility_ann"] * 100, label=s, lw=1.0)
    ax.set(title=f"{C.VOL_WINDOW}-day rolling annualised volatility (%, x sqrt({C.TRADING_DAYS_PER_YEAR}))\n" + label, ylabel="%")
    ax.legend(); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(C.FIG_DIR / "03_volatility.png", dpi=110); plt.close(fig)
    data = {}
    for s, g in m.groupby("symbol"):
        data[s] = dict(sector=C.SYMBOLS.get(s, {}).get("sector", ""), date=g["date"].dt.strftime("%Y-%m-%d").tolist(),
                       close=g["close"].round(2).tolist(), volume=g["volume"].astype(int).tolist())
    start, end = m["date"].min().date(), m["date"].max().date()
    html = TEMPLATE.replace("__DATA__", json.dumps(data, separators=(",", ":"))).replace("__START__", str(start)).replace("__END__", str(end))
    (outdir / "dashboard.html").write_text(html, encoding="utf-8")
