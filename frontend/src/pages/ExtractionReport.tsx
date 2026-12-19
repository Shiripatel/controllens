type Unit = {label:string;count:number;measure:string;active?:boolean;sparse?:boolean;columns?:number};
export type Coverage = {
  kind:string; status:"text"|"partial"|"visual"|"empty"|"failed";
  warnings:string[]; units:Unit[]; stored:number; extracted:number|null; scope?:string;
};
export const readLabels = {text:"Text extracted",partial:"Check coverage",visual:"Visual review",empty:"No usable text",failed:"Extraction failed"};
export default function ExtractionReport({report,note}:{report?:Coverage;note:string}){
  if(!report)return <div className="muted small">Legacy file · {note||"Coverage unknown"}</div>;
  return <details className="read-report">
    <summary><strong className={report.status==="text"?"good-text":"warn-text"}>{readLabels[report.status]}</strong>
      {" · "}{report.kind} · {report.stored.toLocaleString()} characters stored
      {report.extracted!==null&&report.extracted>report.stored?" of "+report.extracted.toLocaleString():""}</summary>
    {report.warnings.map(x=><p key={x} className="warn-text">{x}</p>)}
    {report.scope&&<p>{report.scope}</p>}
    <div className="read-units">{report.units.map((u,i)=>
      <div key={i}><b>{u.label}{u.active?" · sampling sheet":""}</b>
        <span>{u.count.toLocaleString()} {u.measure}{u.columns!==undefined?" · "+u.columns+" columns":""}{u.sparse?" · check original":""}</span></div>)}</div>
    <p className="muted">Counts describe the source extraction. Intake and testing may use smaller excerpts. Reconcile population totals independently.</p>
  </details>;
}
