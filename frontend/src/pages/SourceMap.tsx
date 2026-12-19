import {useState} from "react";
import {api} from "../api";
import {Modal,Loading,ErrorBox,useLoad} from "../components/ui";

type Source={key:string;sha256:string;provider:string;windows:{location:string;chunk_id:string;text:string}[]};
export default function SourceMap({id,close}:{id:number;close:()=>void}){
 const [data,,error]=useLoad<Source>(()=>api.get("/evidence/"+id+"/source-map"),[id]);
 const [index,select]=useState(0);
 const item=data?.windows[index];
 return <Modal title={"E"+id+" · Storage & source map"} onClose={close} wide>
 {error?<ErrorBox msg={error}/>:!data?<Loading/>:<div className="doc-scope">
   <div><b>Original file</b><p>Stored under the application server’s configured evidence folder (CL_STORAGE_DIR).</p>
   <code style={{overflowWrap:"anywhere"}}>{data.key}</code></div>
   <div><b>SHA-256 · File integrity verified</b><p className="mono small" style={{overflowWrap:"anywhere"}}>{data.sha256}</p></div>
   <div><b>Database record · Evidence {id}</b><p>Extracted text and file metadata are stored in the application database. The passages below are generated from that text. Approved design runs retain references to the passages they used.</p></div>
   <div className="banner info">{data.provider==="mock"?"Offline demo · No live model calls.":"Live provider configured. Intake or testing can send evidence to the provider."} Removing a document hides it but retains the original file and audit history.</div>
   {item?<><div className="row between"><b>Passage {index+1} of {data.windows.length}</b>
   <div><button className="ghost sm" disabled={!index} onClick={()=>select(index-1)}>Previous</button> <button className="ghost sm" disabled={index+1>=data.windows.length} onClick={()=>select(index+1)}>Next</button></div></div>
   <small>{item.location} · ID {item.chunk_id}</small>
   <pre style={{whiteSpace:"pre-wrap",overflowWrap:"anywhere",fontSize:12,maxHeight:220,overflow:"auto"}}>{item.text}</pre></>:<p>No text passages available. Inspect the original.</p>}
 </div>}
 </Modal>
}
