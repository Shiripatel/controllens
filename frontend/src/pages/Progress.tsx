import { useState } from "react";
import { Link } from "react-router-dom";
import { label } from "../api";

type Control = {id:number; ref:string; title:string; engagement:string; engagement_id:number; domain:string; status:string; mine:boolean};
const stages = ["Not started","In progress","In review","Completed"];
const colors = ["#a7b7cc","#4273ce","#d69035","#10846f"];
function stage(c: Control) {
  if (c.status === "not_started") return 0;
  if (c.status === "operating_reviewed") return 3;
  return c.status.endsWith("_prepared") ? 2 : 1;
}

export default function Progress({controls}:{controls:Control[]}) {
  const [scope,setScope] = useState("all");
  const [eng,setEng] = useState("");
  const [filter,select] = useState<{i:number;domain?:string}>();
  const available = controls.filter(c => scope === "all" || c.mine);
  const rows = available.filter(c => !eng || String(c.engagement_id) === eng);
  const domains = [...new Set(rows.map(c=>c.domain))].sort();
  const counts = stages.map((_,i)=>rows.filter(c=>stage(c)===i).length);
  const pct = rows.length ? Math.round(counts[3]*100/rows.length) : 0;
  const matrix = domains.map(d=>stages.map((_,i)=>rows.filter(c=>c.domain===d && stage(c)===i).length));
  const peak = Math.max(1,...matrix.flat());
  const found = filter ? rows.filter(c=>(filter.i<0 || stage(c)===filter.i) && (!filter.domain || c.domain===filter.domain)) : [];
  return <>
    <div className="cl-head">
      <div><h1>Testing overview</h1><span className="muted">Control testing across active engagements</span></div>
      <div className="cl-select">
        <select aria-label="Control assignment" value={scope} onChange={e=>{setScope(e.target.value);setEng("");select(undefined);}}>
          <option value="all">All accessible controls</option><option value="mine">Assigned to me</option>
        </select>
        <select aria-label="Engagement" value={eng} onChange={e=>{setEng(e.target.value);select(undefined);}}>
          <option value="">All engagements</option>
          {[...new Map(available.map(c=>[c.engagement_id,c.engagement]))].map(([id,name])=><option key={id} value={id}>{name}</option>)}
        </select>
      </div>
    </div>
    {!rows.length ? <div className="cl-panel">No controls in this view. <Link to="/engagements">Browse engagements</Link></div> :
      <div className="cl-charts">
        <section className="cl-panel">
          <h2>Testing progress</h2>
          <div className="cl-body">
            <button className="cl-ring" aria-label="Show all controls" onClick={()=>select({i:-1})}
              style={{background:"conic-gradient("+colors.map((color,i)=>color+" "+(100*counts.slice(0,i).reduce((a,b)=>a+b,0)/rows.length)+"% "+(100*counts.slice(0,i+1).reduce((a,b)=>a+b,0)/rows.length)+"%").join(",")+")"}}>
              <span><strong>{pct}%</strong>complete</span>
            </button>
            <div className="cl-key">{stages.map((s,i)=><button key={s} onClick={()=>select({i})}><i style={{background:colors[i]}}/>{s}<b>{counts[i]}</b></button>)}</div>
          </div>
          <small>{counts[3]} of {rows.length} controls have completed operating review.</small>
        </section>
        <section className="cl-panel">
          <h2>Testing heatmap</h2>
          <div className="cl-scroll"><div className="cl-grid"><span>Control domain</span>{stages.map(s=><span key={s}>{s}</span>)}</div>
          {domains.map((d,j)=><div className="cl-grid" key={d}><span>{label(d)}</span>
            {matrix[j].map((n,i)=><button key={i} disabled={!n} aria-label={label(d)+", "+stages[i]+", "+n}
              style={{background:n?"hsl(204 54% "+(94-61*n/peak)+"%)":"#f3f6fa",color:n/peak>.59?"white":"#203953"}}
              onClick={()=>select({i,domain:d})}>{n}</button>)}</div>)}</div>
          <small>Darker cells indicate more controls. Select a count to see the work.</small>
        </section>
      </div>}
    {filter && <section className="cl-panel"><div className="cl-head"><h2>{filter.domain && label(filter.domain)+" · "}{stages[filter.i] || "All controls"} ({found.length})</h2>
      <button className="ghost" onClick={()=>select(undefined)}>Close</button></div>
      {!found.length && <p>No matching controls.</p>}
      {found.map(c=><Link className="cl-result" to={"/controls/"+c.id} key={c.id}><b>{c.ref}</b><span>{c.title}<br/><small>{c.engagement}</small></span>{label(c.status)}</Link>)}
    </section>}
  </>;
}
