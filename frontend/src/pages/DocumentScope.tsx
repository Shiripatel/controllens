import {useContext,useState} from "react";
import {api,fmtSize,label} from "../api";
import {Modal,ErrorBox} from "../components/ui";
import {EvidenceDock} from "./Extras";

type Doc={id:number;filename:string;purpose:string;size:number;readable:boolean;visual:boolean;intake_status:string};
type Props={version?:number;agent:string;cid:number;docs:Doc[];demo:boolean;close:()=>void;manage:()=>void;started:()=>void};
const names:Record<string,string>={design:"Design effectiveness",operating:"Operating effectiveness",reviewer:"Reviewer"};
export function DocumentScope({version,agent,cid,docs,demo,close,manage,started}:Props){
 const review=agent==="reviewer";
 const [ids,setIds]=useState(()=>docs.filter(d=>review||d.purpose===agent||d.purpose==="general").map(d=>d.id));
 const [busy,setBusy]=useState(false);
 const [error,report]=useState("");
 const support=docs.some(d=>ids.includes(d.id)&&d.purpose!=="population");
 async function submit(){
   setBusy(true);report("");
   try{await api.post("/controls/"+cid+"/runs",{agent,evidence_ids:ids,confirmed_version:version});started()}
   catch(e){report(e instanceof Error?e.message:"Could not submit run");setBusy(false)}
 }
 return <Modal title={names[agent]+" · Confirm documents"} wide onClose={()=>{if(!busy)close()}}>
  <div className="doc-scope">
   <p>{review?"Review includes every current document and prior test results.":agent==="design"?"Check the policies, procedures and walkthroughs that support this design test.":"Choose the supporting evidence for the sample. The saved sample is supplied separately, including its row values."}</p>
   <div className="row between"><b>{ids.length} of {docs.length} selected</b><button className="ghost sm" disabled={busy} onClick={manage}>Manage documents</button></div>
   <div className="doc-list">{docs.map(d=>{
    const checked=ids.includes(d.id);
    return <label key={d.id}><input type="checkbox" checked={checked} disabled={review||busy||d.purpose==="population"&&agent==="operating"} onChange={()=>setIds(checked?ids.filter(x=>x!==d.id):[...ids,d.id])}/>
      <span><b>E{d.id} · {d.filename}</b><small>{label(d.purpose)} · {fmtSize(d.size)} · {d.purpose==="population"&&agent==="operating"?"Use Sampling for population data":d.readable?"Text available":d.visual?"Visual document":"No extracted text"}</small></span>
      <small>Intake · {label(d.intake_status)}</small>
    </label>})}</div>
    {!review&&!support&&<div className="warn-text">Select at least one supporting document. A population alone cannot support a conclusion.</div>}
    <small>{demo?"Offline demo uses extracted text and keyword matching. No live AI.":"Selected material may be sent to the configured AI provider. Verify evidence permissions first."} A selected document may be truncated. Check the citations in the results.</small>
    {error&&<ErrorBox msg={error}/>}
    <div className="actions"><button disabled={busy} className="ghost" onClick={close}>Cancel</button>
    <button className="primary" disabled={busy||(!review&&!support)} onClick={submit}>{busy?"Submitting…":"Confirm & run"}</button></div>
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
