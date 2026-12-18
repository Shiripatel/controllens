import {useEffect,useState} from "react";
import {Link} from "react-router-dom";
import {api} from "../api";
import {ErrorBox,Loading,useLoad} from "../components/ui";

type Item={id:number;ref:string;title:string;engagement_id:number;mine:boolean};
type RequestItem=Item & {request_id:number;due:string|null};
type Review=Item & {stage:string;submitted:string;for_review:boolean};
type Snapshot={engagements:Record<string,string>;requests:RequestItem[];reviews:Review[]};
const day=(date:Date)=>Date.UTC(date.getFullYear(),date.getMonth(),date.getDate())/86400000;
const short=(d:Date)=>d.toLocaleDateString(undefined,{day:"numeric",month:"short"});
const buckets=["Overdue","Today","Next 7 days","Later","No date"];
function bucket(due:string|null,today:number){
  if(!due)return 4;
  const days=Date.parse(due)/86400000-today;
  return days<0?0:days===0?1:days<=7?2:3;
}

export default function Home(){
 const [data,reload,error]=useLoad<Snapshot>(()=>api.get("/me/dashboard"),[]);
 const [eng,setEng]=useState(""),[mine,setMine]=useState(false);
 const [range,setRange]=useState(-1),[reviewOnly,setReviewOnly]=useState(false);
 useEffect(()=>{const timer=setInterval(()=>{if(!document.hidden)reload()},30000);return ()=>clearInterval(timer)},[reload]);
 if(error)return <ErrorBox msg={error}/>;
 if(!data)return <Loading/>;
 const today=day(new Date());
 const inScope=(x:Item)=>!eng||String(x.engagement_id)===eng;
 const requests=data.requests.filter(x=>inScope(x)&&(!mine||x.mine));
 const reviews=data.reviews.filter(x=>inScope(x)&&(!mine||x.mine||x.for_review));
 const counts=buckets.map((_,i)=>requests.filter(r=>bucket(r.due,today)===i).length);
 const visible=requests.filter(r=>range===-1||bucket(r.due,today)===range);
 const pending=reviews.filter(r=>!reviewOnly||r.for_review);
 const scope=eng+String(mine);
 return <div className="page home audit-home">
   <div className="cl-head"><div><h1>Dashboard</h1><span className="muted">Active engagements · {new Date().toLocaleDateString(undefined,{dateStyle:"long"})}</span></div>
   <div className="cl-select"><select aria-label="Assignment" value={mine?"mine":"all"} onChange={e=>setMine(e.target.value==="mine")}><option value="all">All accessible work</option><option value="mine">My assignments</option></select>
   <select aria-label="Engagement" value={eng} onChange={e=>setEng(e.target.value)}><option value="">All engagements</option>{Object.entries(data.engagements).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select>
   <Link to="/work">Testing &amp; my work →</Link></div></div>
   <section className="cl-panel"><div className="cl-head"><h2>Request timeline</h2><button className="ghost sm" onClick={()=>setRange(-1)}>All open ({requests.length})</button></div>
   <div className="due-strip">{buckets.map((name,i)=><button key={name} aria-pressed={range===i} onClick={()=>setRange(range===i?-1:i)}>
    <span>{name}</span><b>{counts[i]}</b><i style={{width:(100*counts[i]/Math.max(requests.length,1))+"%"}}/></button>)}</div></section>
   <div className="audit-pair">
    <Queue key={"req"+scope+range} title={range<0?"Evidence requests":buckets[range]+" · Requests"} items={visible} names={data.engagements} today={today}/>
    <Queue key={"rev"+scope+reviewOnly} title="Pending sign-offs" items={pending} names={data.engagements} today={today}
      action={<button className="ghost sm" aria-pressed={reviewOnly} onClick={()=>setReviewOnly(!reviewOnly)}>{reviewOnly?"Show all":"For my review ("+reviews.filter(x=>x.for_review).length+")"}</button>}/>
   </div>
 </div>;
}

function Queue({title,items,names,today,action}:{title:string;items:(Review|RequestItem)[];names:Snapshot["engagements"];today:number;action?:React.ReactNode}){
 const [page,go]=useState(0);
 const max=Math.max(0,Math.ceil(items.length/4)-1),current=Math.min(max,page);
 return <section className="cl-panel"><div className="cl-head"><h2>{title} · {items.length}</h2>{action}</div>
 {!items.length&&<p className="muted">{"No "+(action?"sign-offs pending":"open requests")+" in this view."}</p>}
 {items.slice(current*4,current*4+4).map(x=>{
   const request="due" in x;
   const date=request?x.due&&new Date(x.due+"T12:00:00"):new Date(x.submitted);
   const age=date?today-day(date):0;
   return <Link className="audit-item" key={request?x.request_id:x.id} to={"/controls/"+x.id+"?view="+(request?"requests":x.stage)}>
    <div><small>{x.ref} · {names[x.engagement_id]}</small><strong>{x.title}</strong></div>
    <div className={request&&age>0?"late":""}>{request?(date?"Due "+short(date):"No date"):(x.stage==="design"?"Design":"Operating")}
    <small>{request?(age>0?age+"d overdue":date&&age===0?"Today":""):(x.for_review?"Your review · ":"")+Math.max(0,age)+"d waiting"}</small></div>
   </Link>;
 })}
 {max>0&&<div className="cl-head"><small>Page {current+1} of {max+1}</small><div><button className="ghost sm" disabled={!current} onClick={()=>go(current-1)}>Previous</button> <button className="ghost sm" disabled={current===max} onClick={()=>go(current+1)}>Next</button></div></div>}
 </section>;
}
