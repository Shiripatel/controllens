import {readLabels,type Coverage} from "./ExtractionReport";
import {useContext,useState} from "react";
import {api,fmtSize,label} from "../api";
import {Modal,ErrorBox} from "../components/ui";
import {EvidenceDock} from "./Extras";

type Doc={extraction_report?:Coverage;id:number;filename:string;purpose:string;size:number;readable:boolean;visual:boolean;intake_status:string};
type Mapping={attribute_id:string;text:string;evidence_ids:number[];procedures:string[];candidates:{id:number;location:string;excerpt:string;terms:string[]}[]};
type Plan={fingerprint:string;version:number;rows:Mapping[];risk:string;warnings:string[]};
type Props={version?:number;agent:string;cid:number;docs:Doc[];demo:boolean;close:()=>void;manage:()=>void;started:()=>void};
const names:Record<string,string>={design:"Design effectiveness",operating:"Operating effectiveness",reviewer:"Reviewer"};
export function DocumentScope({version,agent,cid,docs,demo,close,manage,started}:Props){
 const [plan,setPlan]=useState<Plan>();
 const review=agent==="reviewer";
 const [ids,setIds]=useState(()=>docs.filter(d=>review||d.purpose===agent||d.purpose==="general").map(d=>d.id));
 const [busy,setBusy]=useState(false);
 const [error,report]=useState("");
 const support=docs.some(d=>ids.includes(d.id)&&d.purpose!=="population");
 async function submit(){
   setBusy(true);report("");
   try{
     if(agent==="design"&&!plan){
       const preview=await api.post<Plan>("/controls/"+cid+"/design-plan",{evidence_ids:ids});
       if(version!==undefined&&preview.version!==version)throw Error("Control changed. Reopen setup.");
       setPlan(preview);setBusy(false);return;
     }
     await api.post("/controls/"+cid+"/runs",{agent,evidence_ids:ids,confirmed_version:version,approval:plan});started()}
   catch(e){report(e instanceof Error?e.message:"Could not submit run");setBusy(false)}
 }
 if(plan){
   const update=(i:number,patch:Partial<Mapping>)=>setPlan({...plan,rows:plan.rows.map((r,j)=>i===j?{...r,...patch}:r)});
   const missing=plan.rows.filter(r=>!r.evidence_ids.length||r.procedures.some(p=>!p.trim())).length;
   return <Modal title="Review design plan" wide onClose={()=>{if(!busy)close()}}>
     <div className="doc-scope">
       <p><b>Risk</b> · {plan.risk}</p>
       <small>Suggested sources use text overlap. Inspect each excerpt and correct the mapping. A match alone does not support a conclusion.</small>
       {plan.warnings.map(w=><div key={w} className="banner warn">{w}</div>)}
       {plan.rows.map((r,i)=><details className="flow-fold" key={r.attribute_id} open={i===0}>
        <summary>{r.attribute_id} · {r.text}　{r.evidence_ids.length? r.evidence_ids.length+" mapped":"Needs evidence"}</summary>
        <label>Procedures for this attribute · one per line<textarea rows={3} disabled={busy} value={r.procedures.join("\n")} onChange={e=>update(i,{procedures:e.target.value.split("\n")})}/></label>
        <div className="doc-list">{docs.filter(d=>ids.includes(d.id)).map(d=>{
          const hit=r.candidates.find(x=>x.id===d.id),checked=r.evidence_ids.includes(d.id);
          return <label key={d.id}><input type="checkbox" checked={checked} disabled={busy} onChange={()=>update(i,{evidence_ids:checked?r.evidence_ids.filter(x=>x!==d.id):[...r.evidence_ids,d.id]})}/>
          <span><b>E{d.id} · {d.filename}</b>{hit?<><small>{hit.location} · matched {hit.terms.join(", ")}</small>{hit.excerpt}</>:<small>No keyword match. Verify manually before selecting.</small>}</span></label>
        })}</div>
       </details>)}
       {error&&<ErrorBox msg={error}/>}
       <div className="actions"><small>{missing?missing+" incomplete attributes":"All attributes mapped · Verify before approval"}</small>
       <button className="ghost" disabled={busy} onClick={()=>{setPlan(undefined);report("")}}>Back</button>
       <button className="primary" disabled={busy||!!missing} onClick={submit}>Approve plan &amp; run</button></div>
     </div>
   </Modal>
 }
 return <Modal title={names[agent]+" · Confirm documents"} wide onClose={()=>{if(!busy)close()}}>
  <div className="doc-scope">
   <p>{review?"Review includes every current document and prior test results.":agent==="design"?"Check the policies, procedures and walkthroughs that support this design test.":"Choose the supporting evidence for the sample. The saved sample is supplied separately, including its row values."}</p>
   <div className="row between"><b>{ids.length} of {docs.length} selected</b><button className="ghost sm" disabled={busy} onClick={manage}>Manage documents</button></div>
   <div className="doc-list">{docs.map(d=>{
    const checked=ids.includes(d.id);
    return <label key={d.id}><input type="checkbox" checked={checked} disabled={review||busy||d.purpose==="population"&&agent==="operating"} onChange={()=>setIds(checked?ids.filter(x=>x!==d.id):[...ids,d.id])}/>
      <span><b>E{d.id} · {d.filename}</b><small>{label(d.purpose)} · {fmtSize(d.size)} · {d.purpose==="population"&&agent==="operating"?"Use Sampling for population data":d.extraction_report?readLabels[d.extraction_report.status]:"Legacy file · check coverage"}</small></span>
      <small>Intake · {label(d.intake_status)}</small>
    </label>})}</div>
    {!review&&!support&&<div className="warn-text">Select at least one supporting document. A population alone cannot support a conclusion.</div>}
    <small>{demo?"Offline demo uses extracted text and keyword matching. No live AI.":"Selected material may be sent to the configured AI provider. Verify evidence permissions first."} A selected document may be truncated. Check the citations in the results.</small>
    {error&&<ErrorBox msg={error}/>}
    <div className="actions"><button disabled={busy} className="ghost" onClick={close}>Cancel</button>
    <button className="primary" disabled={busy||(!review&&!support)} onClick={submit}>{busy?"Preparing…":agent==="design"?"Review design plan":"Confirm & run"}</button></div>
  </div>
 </Modal>;
}

export function RunDocuments({run,docs}:{run?:{id:number;evidence_ids:number[]};docs:Doc[]}){
 const dock=useContext(EvidenceDock);
 if(!run)return null;
 return <details className="card doc-history"><summary>Run #{run.id} · Selected documents ({run.evidence_ids.length})</summary>
 {run.evidence_ids.map(id=>{
 const doc=docs.find(d=>d.id===id);
 return <button key={id} className="ghost sm" disabled={!doc} onClick={()=>dock?.({id})}>E{id} · {doc?.filename||"No longer available"}</button>
 })}</details>;
}
