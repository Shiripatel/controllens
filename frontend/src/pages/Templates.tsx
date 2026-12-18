import { Fragment, useState } from "react";
import { api } from "../api";
import { Loading, useLoad } from "../components/ui";

export default function Templates() {
  const [lib] = useLoad<any>(() => api.get("/library"), []);
  const [open, setOpen] = useState<string | null>(null);
  const [q,search]=useState("");
  if (!lib) return <Loading />;
  return (
    <div className="templates-panel">
      <div className="page-head"><div><h1>ITGC templates</h1><p className="muted">{lib.controls.length} standard controls across 4 domains. Add them to an engagement from its Controls tab, then tailor.</p></div></div>
      <input aria-label="Search templates" placeholder="Search risk, reference or control…" value={q} onChange={e=>search(e.target.value)}/>
      <div className="mx-sheet templates"><table><thead><tr>{["Reference","Control","Domain","Risk","Frequency","Nature","Description"].map(k=><th key={k}>{k}</th>)}</tr></thead>
      <tbody>{lib.controls.filter((c:any)=>[c.ref,c.title,c.risk,c.domain].join(" ").toLowerCase().includes(q.toLowerCase())).map((c:any)=>
        <Fragment key={c.ref}><tr><td><button onClick={()=>setOpen(open===c.ref?null:c.ref)}>{c.ref} {open===c.ref?"−":"+"}</button></td>
        {[c.title,c.domain,c.risk,c.frequency,c.nature,c.description].map((v,i)=><td title={v} key={i}>{v}</td>)}</tr>
        {open===c.ref&&<tr><td colSpan={7}>
                <div className="lib-b">
                  <p>{c.description}</p>
                  <p className="muted"><b>Risk:</b> {c.risk}</p>
                  <div className="grid3">
                    <div><h4>Attributes</h4><ol>{c.attributes.map((a: any) => <li key={a.id}>{a.text}</li>)}</ol></div>
                    <div><h4>Design procedures</h4><ul>{c.design_procedures.map((p: string, i: number) => <li key={i}>{p}</li>)}</ul></div>
                    <div><h4>Operating procedures</h4><ul>{c.operating_procedures.map((p: string, i: number) => <li key={i}>{p}</li>)}</ul></div>
                  </div>
                  <p className="small"><b>Evidence to request:</b> {c.expected_evidence.join(" · ")}</p>
                </div>
        </td></tr>}</Fragment>)}</tbody></table></div>
    </div>
  );
}
