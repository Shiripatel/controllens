import {useMemo,useState} from "react";
import {useNavigate} from "react-router-dom";
import {useUser} from "../App";
import {api} from "../api";
import {ErrorBox,Loading,Modal,useLoad} from "../components/ui";
import Handbook from "./Handbook";
import Templates from "./Templates";

type Entry={ref:string;title:string;domain:string;family:string;kind:string;statement:string;guidance?:string;"assessment-objective":string;methods:Record<string,string>};
type Engagement={id:number;name:string;client:string;status:string};
const normalize=(s:string)=>s.toLowerCase().replace(/[^a-z0-9]+/g," ").trim();
export default function LibraryPage(){
 const [tab,select]=useState("ITGC templates");
 return <div className="page mx-page kb">
  <div><h1>IT audit library</h1><p className="muted">Select a requirement, inspect its assessment guidance and tailor it to an engagement.</p></div>
  <div className="tabs">{["ITGC templates","Auditor handbook","NIST catalog"].map(x=><button key={x} aria-pressed={tab===x} className={x===tab?"active":""} onClick={()=>select(x)}>{x}</button>)}</div>
  {tab==="NIST catalog"?<Catalog/>:tab==="ITGC templates"?<Templates/>:<Handbook/>}
 </div>;
}

function Catalog(){
 const [data,,error]=useLoad<Entry[]>(()=>api.get("/library/nist"),[]);
 const [q,setQ]=useState(""),[family,setFamily]=useState(""),[kind,setKind]=useState("");
 const [ref,open]=useState("AC-2"),[add,setAdd]=useState(false);
 const user=useUser();
 const index=useMemo(()=>data?.map(c=>[normalize([c.ref,c.title,c.family].join(" ")),normalize(JSON.stringify(c))])||[],[data]);
 const rows=useMemo(()=>{
   const query=normalize(q),words=query.split(" ");
   const hits=(data||[]).filter((c,i)=>(!family||c.domain===family)&&(!kind||kind===c.kind)&&words.every(t=>index[i][1].includes(t)));
   if(!query)return hits;
   const rank=(c:Entry)=>normalize(c.ref)===query?0:normalize(c.title).includes(query)?1:normalize(c.ref).startsWith(query)?2:3;
   return hits.sort((a,b)=>rank(a)-rank(b));
 },[q,family,kind,data,index]);
 if(error)return <ErrorBox msg={error}/>;
 if(!data)return <Loading/>;
 const families=new Map(data.map(c=>[c.domain,c.family]));
 const item=rows.find(c=>c.ref===ref)||rows[0];
 return <>
 <div className="kb-source"><b>NIST SP 800-53 &amp; 800-53A · 5.2.0</b>　{data.filter(c=>c.kind==="Base").length} base controls · {data.filter(c=>c.kind==="Enhancement").length} enhancements · {families.size} families　<a href="https://github.com/usnistgov/oscal-content/tree/main/nist.gov/SP800-53/rev5" target="_blank" rel="noreferrer">Source ↗</a></div>
 <div className="mx-tools">
 <input aria-label="Search catalog" placeholder="Search ID, risk, procedure or evidence…" value={q} onChange={e=>{setQ(e.target.value);open("")}}/>
 <select aria-label="Control family" value={family} onChange={e=>{setFamily(e.target.value);open("")}}><option value="">All families</option>{[...families].map(([k,v])=><option key={k} value={k}>{k} · {v}</option>)}</select>
 <select aria-label="Type" value={kind} onChange={e=>{setKind(e.target.value);open("")}}><option value="">All types</option><option value="Base">Base controls</option><option value="Enhancement">Enhancements</option></select>
 <button className="ghost" onClick={()=>{setQ("");setKind("");setFamily("");open("AC-2")}}>Reset</button>
 <span className="muted">{rows.length.toLocaleString()} results</span>
 </div>
 {!item?<p>No controls match these filters.</p>:<div className="kb-split">
 <div className="mx-sheet templates" key={family+kind+q}><table><thead><tr><th>Reference</th><th>Control</th><th>Family</th><th>Type</th></tr></thead><tbody>
 {rows.map(c=><tr key={c.ref} className={c===item?"picked":""} onClick={()=>open(c.ref)}><td><button>{c.ref}</button></td><td title={c.title}>{c.title}</td><td title={c.family}>{c.family}</td><td>{c.kind}</td></tr>)}
 </tbody></table></div>
 <section className="kb-detail" key={item.ref}><span className="muted">{item.ref}　·　{item.family}</span><h2>{item.title}</h2>
 {user.role!=="viewer"&&<button className="primary" onClick={()=>setAdd(true)}>Tailor &amp; add to RCM</button>}
 <p className="muted small">Adapted reference. Set bracketed values using your approved policy. Verify applicability against the source.</p>
 <h3>Requirement</h3><p>{item.statement}</p>
 {Object.entries({"Assessment objectives":item["assessment-objective"],...item.methods,Guidance:item.guidance}).map(([k,v])=>v&&<details key={k}><summary>{k}</summary><p>{v}</p></details>)}
 </section>
 {add&&<Tailor item={item} close={()=>setAdd(false)}/>}
 </div>}</>;
}

function Tailor({item,close}:{item:Entry;close:()=>void}){
 const [engs,,err]=useLoad<Engagement[]>(()=>api.get("/engagements"),[]);
 const [lib]=useLoad<{frequencies:string[]}>(()=>api.get("/library"),[]);
 const [eid,set]=useState("");
 const [eng,,loadErr]=useLoad<any>(()=>eid?api.get("/engagements/"+eid):Promise.resolve(null),[eid]);
 const [busy,save]=useState(false),[msg,report]=useState("");
 const nav=useNavigate();
 const fields={activity:"Actual control activity, owner and timing",risk:"Risk addressed",criteria:"Testable attributes, one per line",evidence:"Evidence to request, one per line"};
 return <Modal wide title={item.ref+" · "+item.title} onClose={()=>{if(!busy)close()}}>
 <form className="kb-form" onSubmit={async e=>{
   e.preventDefault();
   const body=Object.fromEntries(new FormData(e.currentTarget));
   save(true);report("");
   try{const r=await api.post("/engagements/"+eid+"/controls/from-nist",{...body,ref:item.ref,system_id:body.system_id?Number(body.system_id):null});nav("/controls/"+r.id)}
   catch(error){report(String(error));save(false)}
 }}>
 <p>{item.statement}</p>
 <div className="grid2">
 <label>Active engagement<select required value={eid} onChange={e=>set(e.target.value)}><option value="">Select engagement</option>{engs?.filter(x=>x.status==="active").map(x=><option value={x.id} key={x.id}>{x.client} · {x.name}</option>)}</select></label>
 <label>System<select key={eid} name="system_id"><option value="">Engagement-wide</option>{eng?.id===Number(eid)&&eng.systems.map((s:any)=><option key={s.id} value={s.id}>{s.name}</option>)}</select></label>
 {Object.entries({frequency:lib?.frequencies||[],nature:["Manual","IT-dependent manual","Automated"],risk_rating:["Low","Moderate","High"]}).map(([k,values])=><label key={k}>{k.replace("_"," ")}<select name={k} required><option value="">Select…</option>{values.map(v=><option key={v}>{v}</option>)}</select></label>)}
 </div>
 {Object.entries(fields).map(([k,v])=><label key={k}>{v}<textarea name={k} required rows={2}/></label>)}
 <p className="muted">Review the generated procedures before testing. This action creates one control and does not start an agent.</p>
 {(msg||err||loadErr)&&<ErrorBox msg={msg||err||loadErr||""}/>}
 <button className="primary" disabled={busy||!eid||eng?.id!==Number(eid)}>Add control and open workpaper</button>
 </form></Modal>
}
