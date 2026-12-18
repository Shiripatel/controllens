import {useState} from "react";
import {api} from "../api";
import {ErrorBox} from "../components/ui";
import {EvidenceTab} from "./Extras";

type Group="risks"|"attributes"|"procedures";
type Attribute={id:string;text:string};
type Suggestions=Record<Group,string[]>&{provider:string};
const names={risks:"Risks",attributes:"Control attributes",procedures:"Test procedures"};
const labels=["Control details","Risks & attributes","Procedures"];
const clean=(s:string)=>s.trim().toLowerCase();

export default function AgentSetup({c,stage,evidence,refresh,cancel,complete}:any){
 const [base]=useState(c);
 const [step,setStep]=useState(0),[docs,showDocs]=useState(false);
 const [description,describe]=useState<string>(base.description);
 const [objective,define]=useState<string>(base.objective||"");
 const key=stage+"_procedures";
 const [risks,setRisks]=useState<string[]>(base.risk?base.risk.split("\n"):[""]);
 const [attrs,setAttrs]=useState<Attribute[]>(base.attributes);
 const [procedures,setProcedures]=useState<string[]>(base[key]);
 const [suggestions,suggest]=useState<Suggestions>();
 const [busy,working]=useState(false),[error,report]=useState("");
 const mock=base.ai_provider==="mock";
 const groups={risks,attributes:attrs.map(a=>a.text),procedures};
 const valid=(items:string[])=>items.length>0&&items.every(x=>!!x.trim())&&new Set(items.map(clean)).size===items.length;
 const ready=[!!description.trim(),valid(risks)&&valid(groups.attributes),valid(procedures)];
 const version=base.row_version;
 const changes:Record<string,unknown>={};
 const updated:Record<string,unknown>={description,objective,risk:risks.join("\n"),attributes:attrs,[key]:procedures};
 for(const k in updated)if(JSON.stringify(updated[k])!==JSON.stringify(base[k]))changes[k]=updated[k];
 const dirty=Object.keys(changes).length>0;
 const affectsDesign=Object.keys(changes).some(k=>k!=="operating_procedures");
 const restart=stage==="operating"&&affectsDesign;
 const revokes=base.signoffs.some((s:any)=>!s.revoked&&(affectsDesign||s.stage==="operating"&&dirty));
 function add(k:Group,value=""){
   if(k==="risks")setRisks([...risks,value]);
   if(k==="procedures")setProcedures([...procedures,value]);
   if(k==="attributes"){
     let n=1;while([...base.attributes,...attrs].some(a=>a.id==="A"+n))n++;
     setAttrs([...attrs,{id:"A"+n,text:value}]);
   }
 }
 function edit(k:Group,index:number,text?:string){
   const rows=groups[k].slice();
   if(text===undefined)rows.splice(index,1);else rows[index]=text;
   if(k==="risks")setRisks(rows);
   if(k==="procedures")setProcedures(rows);
   if(k==="attributes")setAttrs(text===undefined?attrs.filter((_,i)=>i!==index):attrs.map((a,i)=>i===index?{...a,text}:a));
 }
 async function draft(){
   working(true);report("");
   try{suggest(await api.post("/controls/"+base.id+"/suggest-plan",{stage,description,objective,risks,attributes:groups.attributes}))}
   catch(e){report(String(e))}finally{working(false)}
 }
 async function save(run:boolean){
   working(true);report("");
   try{
     const row=dirty?await api.patch("/controls/"+base.id,{row_version:version,...changes}):base;
     complete(run?(restart?"design":stage):null,row.row_version);
   }catch(e){report(String(e));working(false)}
 }
 function list(k:Group){
   const items=groups[k];
   const options=suggestions?.[k].filter(x=>!items.some(v=>clean(v)===clean(x)));
   return <section className="brief-list"><div className="row between"><h3>{names[k]}</h3>
    <button className="linkbtn" onClick={()=>add(k)}>+ Add</button></div>
    {items.map((v,i)=><div className="brief-row" key={k==="attributes"?attrs[i].id:i}>
     <span>{k==="attributes"?attrs[i].id:(k==="risks"?"R":"P")+(i+1)}</span>
     <textarea rows={2} aria-label={names[k]+" "+(i+1)} value={v} onChange={e=>edit(k,i,e.target.value)}/>
     <button className="icon" aria-label={"Remove "+names[k]+" "+(i+1)} onClick={()=>edit(k,i)}>×</button>
    </div>)}
    {options?.map(v=><button className="proposal" key={v} onClick={()=>add(k,v)}>+ {v}</button>)}
    {options?.length===0&&<small>No additional suggestions for this section.</small>}
    {!valid(items)&&<div className="warn-text small">Enter at least one item and remove blank or duplicate rows.</div>}
   </section>
 }
 return <div className="brief">
   <div className="brief-head"><div><small>{stage==="design"?"Design effectiveness":"Operating effectiveness"} · {base.ref}</small><h2>{base.title}</h2></div>
     <button className="ghost" onClick={()=>showDocs(!docs)}>{docs?"Return to setup":"Documents ("+evidence.length+")"}</button></div>
   <nav aria-label="Agent setup">{labels.map((l,i)=><button key={l} disabled={busy||i>step&&!ready.slice(0,i).every(Boolean)} aria-current={step===i?"step":undefined} onClick={()=>{setStep(i);showDocs(false)}}>{i+1}　{l}</button>)}</nav>
   {docs?<div className="stack"><EvidenceTab c={c} evidence={evidence} locked={false} refresh={refresh} setup/></div>:<>
    {step===0?<div className="brief-fields">
     <div className="brief-meta"><span>{base.system?.name||"Engagement-wide"}</span><span>{base.frequency}</span><span>{base.nature}</span><span>{base.engagement.period_start} – {base.engagement.period_end}</span></div>
     <label>Control description<textarea rows={4} value={description} onChange={e=>{describe(e.target.value);suggest(undefined)}}/></label>
     <label>Control objective<textarea rows={2} value={objective} onChange={e=>{define(e.target.value);suggest(undefined)}}/></label>
    </div>:<>
     <div className="brief-draft"><small>{mock?"Offline mode · Suggestions use the control template.":"AI uses the current control details, risks and attributes. Review each suggestion before adding it."}</small>
       <button className="ghost sm" disabled={busy} onClick={draft}>{busy?"Working…":mock?"Check template":"Suggest with AI"}</button></div>
     {step===1?<>{list("risks")}{list("attributes")}</>:<>
      <details><summary>Review {attrs.length} attributes</summary>{attrs.map(a=><p key={a.id}>{a.id} · {a.text}</p>)}</details>
      {list("procedures")}
      <p className="muted small">{dirty?"Saving updates this engagement’s control and its workpaper.":"The existing control definition will be used."} Testing starts only after you confirm the documents.</p>
      {revokes&&<p className="banner warn">Your changes will revoke affected sign-offs. {restart?"Design must be reviewed again before operating testing.":""}</p>}
     </>}
    </>}
    {error&&<ErrorBox msg={error}/>}
    <div className="brief-foot"><button className="linkbtn" disabled={busy} onClick={()=>{if(!dirty||confirm("Discard your unsaved control edits?"))cancel()}}>Cancel</button>
     {step>0&&<button className="ghost" disabled={busy} onClick={()=>setStep(step-1)}>Back</button>}
     {step<2?<button className="primary" disabled={busy||!ready[step]} onClick={()=>setStep(step+1)}>Continue →</button>:<>
      <button className="ghost" disabled={busy||!ready.every(Boolean)} onClick={()=>save(false)}>Save & exit</button>
      <button className="primary" disabled={busy||!ready.every(Boolean)} onClick={()=>save(true)}>{restart?"Save & reopen design":"Confirm & choose evidence"}</button></>}
    </div>
   </>}
 </div>;
}
