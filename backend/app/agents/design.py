"""Design Effectiveness agent.

Steps: 1 Set context -> 2 Map risk to attributes -> 3 Map attributes to procedures
-> 4 Map procedures to evidence & evaluate -> 5 Check citations (guardrail)
-> 6 Roll up proposed conclusion (deterministic)."""
from . import prompts
from .design_plan import fingerprint, passages
from ..config import get_settings
from types import SimpleNamespace
from .common import (norm, control_block, evidence_block, evidence_attachments, validate_citations, keywords, find_line,
                     CITATION_SCHEMA)
from .llm import call_structured
from .runner import RunContext, StepFailed

PLAN_SCHEMA = {
    "type": "object",
    "properties": {
        "attributes": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "attribute_id": {"type": "string"},
                "addresses_risk": {"type": "string"},
                "procedures": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["attribute_id", "addresses_risk", "procedures"]}},
        "suggested_additional_attributes": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["attributes"],
}

EVAL_SCHEMA = {
    "type": "object",
    "properties": {
        "attribute_results": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "attribute_id": {"type": "string"},
                "design_assessment": {"type": "string", "enum": ["adequate", "inadequate", "unable_to_assess"]},
                "implemented": {"type": "string", "enum": ["yes", "no", "unable_to_assess"]},
                "procedure_evidence_map": {"type": "array", "items": {
                    "type": "object",
                    "properties": {"procedure": {"type": "string"},
                                   "evidence_ids": {"type": "array", "items": {"type": "string"}}},
                    "required": ["procedure", "evidence_ids"]}},
                "citations": CITATION_SCHEMA,
                "reasoning": {"type": "string"},
            },
            "required": ["attribute_id", "design_assessment", "implemented", "citations", "reasoning"]}},
        "gaps": {"type": "array", "items": {"type": "string"}},
        "evidence_requests": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": ["attribute_results", "summary"],
}


def run(ctx: RunContext) -> dict:
    c = ctx.control
    approved = ctx.run.approved_plan
    if approved and approved["fingerprint"] != fingerprint(c, ctx.evidence):
        raise StepFailed("The approved control or evidence changed. Rebuild the plan.")
    mapping = {r["attribute_id"]: r for r in approved["attributes"]} if approved else {}

    excerpts = {}
    if approved:
        pairs = sum(len(r["evidence_ids"]) for r in mapping.values())
        budget = get_settings().max_evidence_chars // pairs
        if budget < 1400:
            raise StepFailed("Too many mappings for the text budget. Narrow the scope before retrying.")
        for aid, row in mapping.items():
            for e in ctx.evidence:
                if e.id in row["evidence_ids"]:
                    excerpts[aid, e.id] = passages(e, row["text"]+" "+" ".join(row["procedures"]), budget)

    def allowed(aid):
        if not approved:
            return ctx.evidence
        return [SimpleNamespace(id=e.id, filename=e.filename, purpose=e.purpose,
                                extracted_text="\n".join(p["text"] for p in excerpts[aid, e.id]),
                                extraction_note=e.extraction_note)
                for e in ctx.evidence if e.id in mapping[aid]["evidence_ids"]]


    def set_context():
        if not c.attributes:
            raise StepFailed("Control has no attributes. Add attributes before running DE.")
        return {
            "control": f"{c.ref} {c.title}",
            "system": c.system.name if c.system else None,
            "attributes": len(c.attributes),
            "evidence_files": [{"id": f"E{e.id}", "file": e.filename, "purpose": e.purpose,
                                "readable": bool(e.extracted_text)} for e in ctx.evidence],
            "warnings": ([] if ctx.evidence else ["No evidence uploaded - results will be 'unable to assess'"]),
        }

    ctx.step("context", "Set context", set_context)

    # --- Steps 2+3: plan
    def mock_plan():
        return {"attributes": [
            {"attribute_id": a["id"],
             "addresses_risk": f"Helps prevent: {c.risk[:120]}",
             "procedures": c.design_procedures or ["Inspect supporting documentation"]}
            for a in c.attributes], "suggested_additional_attributes": []}

    if approved:
        plan = ctx.step("plan", "Load auditor-approved procedures and evidence", lambda: approved)
    else:
        plan = ctx.step("plan", "Map risk to attributes and procedures", lambda: call_structured(
        tool_name="record_design_plan", tool_description="Record the DE plan",
        schema=PLAN_SCHEMA, system=prompts.DESIGN_PLAN,
        user=control_block(c) + "\n\nStandard Design procedures:\n- " + "\n- ".join(c.design_procedures),
        mock=mock_plan, role="plan"))

    # --- Step 4: evaluate against evidence
    def mock_eval():
        results = []
        for a in c.attributes:
            ev, line = find_line(allowed(a["id"]), keywords(a["text"]), prefer=("design", "general"))
            if ev:
                results.append({"attribute_id": a["id"], "design_assessment": "adequate",
                                "implemented": "yes",
                                "procedure_evidence_map": [{"procedure": p, "evidence_ids": [f"E{ev.id}"]}
                                                           for p in mapping.get(a["id"], {}).get("procedures", c.design_procedures[:1])],
                                "citations": [{"evidence_id": f"E{ev.id}", "locator": "", "excerpt": line}],
                                "reasoning": f"[offline mock] {ev.filename} contains text matching this attribute."})
            else:
                results.append({"attribute_id": a["id"], "design_assessment": "unable_to_assess",
                                "implemented": "unable_to_assess", "procedure_evidence_map": [],
                                "citations": [], "reasoning": "[offline mock] No matching evidence found."})
        gaps = [f"{r['attribute_id']}: no supporting evidence" for r in results if not r["citations"]]
        return {"attribute_results": results, "gaps": gaps,
                "evidence_requests": [f"Provide: {x}" for x in c.expected_evidence] if gaps else [],
                "summary": "[offline mock] Keyword-based evaluation. Set CL_ANTHROPIC_API_KEY for AI evaluation."}

    plan_txt = "\n".join(f"{p['attribute_id']}: {'; '.join(p['procedures'])}" for p in plan["attributes"])
    if approved:
        plan_txt += "\nUse only the listed sources for each attribute:\n" + "\n".join(
            f"{aid}: " + ", ".join(f"E{i}" for i in row["evidence_ids"]) for aid, row in mapping.items())
    inputs = [e for e in ctx.evidence if not approved or any(e.id in r["evidence_ids"] for r in mapping.values())]
    source_text = evidence_block(inputs) if not approved else "\n".join(
        f"Attribute {aid} · E{eid} · {p['location']}\n{p['text']}"
        for (aid, eid), parts in excerpts.items() for p in parts)
    evaluation = ctx.step("evaluate", "Map procedures to evidence and evaluate", lambda: call_structured(
        tool_name="record_design_evaluation", tool_description="Record DE evaluation per attribute",
        schema=EVAL_SCHEMA, system=prompts.DESIGN_EVALUATE,
        user=f"{control_block(c)}\n\nPLAN:\n{plan_txt}\n\n{source_text}",
        mock=mock_eval, role="evaluate", attachments=evidence_attachments(inputs)))

    # --- Step 5: guardrail - verify citations, downgrade unsupported claims
    def check():
        known = {a["id"] for a in c.attributes}
        seen = set()
        for r in evaluation["attribute_results"]:
            if r["attribute_id"] not in known or r["attribute_id"] in seen:
                raise StepFailed("Unexpected or duplicate attribute in the evaluation.")
            seen.add(r["attribute_id"])
            r["citations"], flags = validate_citations(r.get("citations", []), allowed(r["attribute_id"]),
                                                       r["attribute_id"])
            ctx.flags.extend(flags)
            supported = any(cit.get("verified") is True for cit in r["citations"])
            if approved:
                row = mapping[r["attribute_id"]]
                for citation in r["citations"]:
                    quote = norm(citation.get("excerpt", ""))
                    matches = [part for eid in row["evidence_ids"] for part in excerpts[r["attribute_id"], eid]
                               if quote and citation["evidence_id"] == f"E{eid}" and quote in norm(part["text"])]
                    citation["verified"] = bool(matches)
                    if matches:
                        hit = matches[0]
                        citation.update(chunk_id=hit["chunk_id"], source_sha256=hit["source_sha256"],
                                        locator=hit["location"], matching_windows=len(matches))
                supported = any(cit["verified"] for cit in r["citations"])
                if ctx.run.provider == "mock":
                    r["design_assessment"] = r["implemented"] = "unable_to_assess"
                    r["reasoning"] += " Keyword matches require human assessment."
                r["approved_sources"] = row["evidence_ids"]
                r["approved_procedures"] = row["procedures"]
                r["passages"] = [{"id": eid, "location": p["location"], "terms": p["terms"], "chunk_id": p["chunk_id"], "source_sha256": p["source_sha256"]}
                                 for eid in row["evidence_ids"] for p in excerpts[r["attribute_id"], eid]]
                if not r["passages"] or any(not ctx_doc.extracted_text for ctx_doc in allowed(r["attribute_id"])):
                    supported = False
                if not supported:
                    r["design_assessment"] = r["implemented"] = "unable_to_assess"
                    r["downgraded"] = True
                    r["reasoning"] = "No verified text citation from an approved source. Inspect the documents manually."
                    ctx.flags.append(dict(type="unsupported_assessment", where=r["attribute_id"],
                                          detail="No verified citation from mapped documents."))
            if r["design_assessment"] == "adequate" and not supported:
                r["design_assessment"] = "unable_to_assess"
                r["downgraded"] = True
                ctx.flags.append({"type": "unsupported_conclusion", "where": r["attribute_id"],
                                  "detail": "Marked adequate without verified evidence; changed to unable_to_assess"})
            if r["implemented"] == "yes" and not supported:
                r["implemented"] = "unable_to_assess"
                r["downgraded"] = True
        for missing in known - seen:
            ctx.flags.append({"type": "attribute_not_evaluated", "where": missing,
                              "detail": "Agent did not return a result for this attribute"})
            evaluation["attribute_results"].append({
                "attribute_id": missing, "design_assessment": "unable_to_assess",
                "implemented": "unable_to_assess", "citations": [], "reasoning": "Not evaluated by agent"})
        return {"flags": ctx.flags, "attributes_checked": len(seen)}

    ctx.step("guardrails", "Verify evidence citations", check)

    # --- Step 6: deterministic roll-up
    def conclude():
        rs = evaluation["attribute_results"]
        design = [r["design_assessment"] for r in rs]
        impl = [r["implemented"] for r in rs]
        if "inadequate" in design:
            d = "not_effective"
        elif "unable_to_assess" in design:
            d = "insufficient_evidence"
        else:
            d = "effective"
        if "no" in impl:
            i = "not_implemented"
        elif "unable_to_assess" in impl:
            i = "insufficient_evidence"
        else:
            i = "implemented"
        return {"design": d, "implementation": i,
                "basis": "All attributes must be adequate and implemented; any inadequate attribute "
                         "fails design; any unassessed attribute means more evidence is needed."}

    if approved and any(r.get("downgraded") for r in evaluation["attribute_results"]):
        evaluation["summary"] = "Some mapped evidence could not be verified. Review flagged attributes manually."
    proposed = ctx.step("conclude", "Propose conclusion", conclude)
    return {"plan": plan, "evaluation": evaluation, "proposed_conclusion": proposed}
