import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api, label } from "../api";
import { useUser } from "../App";
import { ErrorBox, Loading, Modal, useLoad } from "../components/ui";

const agents = {design:"Design & implementation",operating:"Operating effectiveness",reviewer:"Reviewer"};
type Agent = keyof typeof agents;
const keys = Object.keys(agents) as Agent[];
type Row = {
  id:number;ref:string;title:string;domain:string;engagement:string;status:string;mine:boolean;
  description:string;risk:string;risk_rating:string;system?:{name:string};nature:string;frequency:string;
  blockers:Record<Agent,string>;runs:Partial<Record<Agent,{status:string;id:number}>>; files:number;requests:{open:number};support:boolean;
  signed:string[];sampled:boolean;requires_sample:boolean;open_exceptions:number;preparer:string;reviewer:string;
  design_conclusion?:{design:string;implementation:string};operating_conclusion?:{operating:string};
};
const live = (c:Row)=>keys.some(k=>["queued","running"].includes(c.runs[k]?.status || ""));
const failed = (c:Row)=>keys.some(k=>c.runs[k]?.status==="failed");
const blocker=(c:Row,k:Agent)=>c.blockers[k];
const queues:Record<string,(c:Row)=>boolean>={
  "Agent active":live,"Failed runs":failed,"Open exceptions":c=>c.open_exceptions>0,
  "Awaiting review":c=>c.status.endsWith("_prepared"),"Open requests":c=>c.requests.open>0,
};
export function AgentSummary({rows}:{rows:Row[]}) {
  return <section className="mx-summary">{Object.entries(queues).map(([name,test])=>
    <Link key={name} to={"/matrix?queue="+encodeURIComponent(name)}><span>{name}</span><b>{rows.filter(test).length}</b></Link>)}</section>;
}
export default function AllControls() {
  const [data,refresh,error]=useLoad<{controls:Row[]}>(()=>api.get("/me/work"),[]);
  const user=useUser();
  if(error) return <ErrorBox msg={error}/>;
  if(!data) return <Loading/>;
  return <div className="page mx-page"><div><h1>Risk &amp; control matrix</h1>
    <p className="muted">All active engagements · Open a reference for the workpaper or select controls to run an agent.</p></div>
    <Matrix rows={data.controls} locked={user.role==="viewer"} refresh={refresh} portfolio/></div>;
}

const fields:Record<string,(c:Row)=>string>={
  Reference:c=>c.ref,Control:c=>c.title,Engagement:c=>c.engagement,Domain:c=>c.domain,
  Rating:c=>c.risk_rating,Evidence:c=>c.files+" files · "+c.requests.open+" open",
  "Latest agent":c=>{const k=keys.filter(a=>c.runs[a]).sort((a,b)=>c.runs[b]!.id-c.runs[a]!.id)[0];return k?label(k)+" · "+label(c.runs[k]?.status):"Not run"},
  "Testing stage":c=>label(c.status),"Design result":c=>label(c.design_conclusion?.design),
  Implementation:c=>label(c.design_conclusion?.implementation),"Operating result":c=>label(c.operating_conclusion?.operating),
  Exceptions:c=>String(c.open_exceptions),Preparer:c=>c.preparer,Reviewer:c=>c.reviewer,
  Risk:c=>c.risk,Description:c=>c.description,System:c=>c.system?.name||"",Frequency:c=>c.frequency,Nature:c=>c.nature,
  "Design agent":c=>label(c.runs.design?.status),"Operating agent":c=>label(c.runs.operating?.status),
  "Reviewer agent":c=>label(c.runs.reviewer?.status),
  "Sign-offs":c=>c.signed.map(x=>label(x.replace(":"," "))).join(", "),
};
export function Matrix({rows,locked,refresh,portfolio=false}:{rows:Row[];locked:boolean;refresh:()=>void;portfolio?:boolean}) {
  const [params]=useSearchParams();
  const [queue,setQueue]=useState(portfolio && Object.hasOwn(queues,params.get("queue")||"") ? params.get("queue")! : "");
  const [q,search]=useState(""),[domain,setDomain]=useState(""),[eng,setEng]=useState(""),[status,setStatus]=useState("");
  const [sort,setSort]=useState("Reference"),[desc,reverse]=useState(false);
  const [hide,hideCols]=useState<string[]>([]),[ids,pick]=useState<number[]>([]);
  const [agent,setAgent]=useState<Agent>("design"),[plan,preview]=useState(false);
  const [busy,working]=useState(false),[results,report]=useState<Record<number,string>>({});
  const [wrap,setWrap]=useState(false);
  useEffect(()=>{const timer=setInterval(()=>{if(!document.hidden && !plan) refresh()},10000);return ()=>clearInterval(timer)},[refresh,plan]);
  const columns=Object.keys(fields).filter(k=>portfolio||k!=="Engagement");
  const show=columns.filter(k=>!hide.includes(k));
  if(queue==="Failed runs" || queue==="Agent active"){
    const index=show.indexOf("Latest agent");
    if(index>=0) show.splice(index,1);
    show.splice(2,0,...show.filter(k=>k.endsWith(" agent")).map(k=>show.splice(show.indexOf(k),1)[0]));
  }
  const visible=rows.filter(c=>(!domain||domain===c.domain)&&(!eng||eng===c.engagement)&&(!status||status===c.status)
    &&(!queue||queues[queue]?.(c))&&(!q||columns.some(k=>String(fields[k](c)||"").toLowerCase().includes(q.toLowerCase()))))
    .sort((a,b)=>(desc?-1:1)*(fields[sort](a)||"").localeCompare(fields[sort](b)||"",undefined,{numeric:true}));
  const selected=visible.filter(c=>ids.includes(c.id));
  const eligible=selected.filter(c=>!blocker(c,agent));
  const done=Object.keys(results).length>0;
  function download(){
    const csv=[show,...visible.map(c=>show.map(k=>fields[k](c)||""))]
      .map(row=>row.map(v=>'"'+(/^[\s]*[=+@-]/.test(v)?"'":"")+v.replace(/"/g,'""')+'"').join(",")).join("\r\n");
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob(["\ufeff",csv],{type:"text/csv;charset=utf-8"}));
    a.download="ControlLens-RCM.csv";
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  }
  async function run(){
    working(true);
    for(const c of eligible){
      try {
        const r=await api.post<any>("/controls/"+c.id+"/runs",{agent,matrix:true});
        report(x=>({...x,[c.id]:"Submitted #"+r.id}));
      } catch(e){report(x=>({...x,[c.id]:String(e)}))}
    }
    working(false);refresh();
  }
  function filter(name:string,values:string[],v:string,set:(s:string)=>void){
    return <select aria-label={name} value={v} onChange={e=>{pick([]);set(e.target.value)}}><option value="">{name}</option>
      {[...new Set(values)].sort().map(x=><option key={x} value={x}>{label(x)}</option>)}</select>;
  }
  return <div className="mx">
    <div className="mx-tools">
      <input aria-label="Search matrix" placeholder="Search control, risk, owner…" value={q} onChange={e=>{pick([]);search(e.target.value)}}/>
      {portfolio&&filter("All engagements",rows.map(c=>c.engagement),eng,setEng)}
      {filter("All domains",rows.map(c=>c.domain),domain,setDomain)}
      {filter("All stages",rows.map(c=>c.status),status,setStatus)}
      {filter("All queues",Object.keys(queues),queue,setQueue)}
      <details className="colmenu"><summary>Columns</summary><div className="colmenu-b">{columns.slice(2).map(k=>
        <label key={k} className="check"><input type="checkbox" checked={!hide.includes(k)} onChange={()=>hideCols(hide.includes(k)?hide.filter(x=>x!==k):[...hide,k])}/>{k}</label>)}</div></details>
      <button className="ghost" onClick={()=>setWrap(!wrap)}>{wrap?"Compact":"Wrap text"}</button>
      <button className="ghost" onClick={download}>Export CSV</button>
      <button className="ghost" onClick={refresh}>Refresh</button>
    </div>
    <div className="mx-bar"><b>{visible.length} controls</b><span>{selected.length} selected</span>
      {!locked&&<button className="primary" disabled={!selected.length} onClick={()=>{report({});preview(true)}}>Run AI testing</button>}</div>
    <div className={"mx-sheet"+(wrap?" wrap":"")}><table><thead><tr>
      <th>{!locked&&<input type="checkbox" aria-label="Select visible controls" checked={!!visible.length&&visible.length===selected.length}
        onChange={e=>pick(e.target.checked?visible.map(c=>c.id):[])}/>}</th>
      {show.map(k=><th key={k}><button onClick={()=>{reverse(sort===k&&!desc);setSort(k)}}>{k}{sort===k?(desc?" ↓":" ↑"):""}</button></th>)}
    </tr></thead><tbody>
      {visible.map(c=><tr key={c.id} className={ids.includes(c.id)?"picked":""}>
        <td>{!locked&&<input type="checkbox" aria-label={"Select "+c.ref} checked={ids.includes(c.id)} onChange={e=>pick(e.target.checked?[...ids,c.id]:ids.filter(x=>x!==c.id))}/>}</td>
        {show.map((k,i)=><td key={k} title={fields[k](c)||"—"}>{i<2?<Link to={"/controls/"+c.id}>{fields[k](c)}</Link>:
          <span className={k==="Latest agent"?(live(c)?"mx-live":failed(c)?"mx-fail":""):k==="Exceptions"&&c.open_exceptions?"mx-fail":""}>{fields[k](c)||"—"}</span>}</td>)}
      </tr>)}
    </tbody></table></div>
    {!visible.length&&<p>No matching controls. Check the filters or add controls in an engagement.</p>}
    {plan&&<Modal title="Review agent run" wide onClose={()=>{if(!busy){preview(false);if(done)pick([])}}}>
      <select aria-label="Testing agent" value={agent} disabled={busy||done} onChange={e=>setAgent(e.target.value as Agent)}>
        {keys.map(k=><option key={k} value={k}>{agents[k]}</option>)}</select>
      <p>{eligible.length} eligible · {selected.length-eligible.length} blocked. Bulk runs include all attached documents per control. Open a control to select specific files. Existing runs may be repeated. Human sign-off stays separate.</p>
      <div className="mx-review">{selected.map(c=><div className="mx-line" key={c.id}><b>{c.ref}</b><span>{c.title} · {c.engagement||c.domain}</span><strong className={blocker(c,agent)?"mx-blocked":"mx-ready"}>{results[c.id]||blocker(c,agent)||"Eligible"}</strong></div>)}</div>
      <button className="primary" disabled={busy||!eligible.length||done} onClick={run}>{busy?"Submitting…":done?"Submission finished":"Confirm and run "+eligible.length}</button>
    </Modal>}
  </div>;
}
