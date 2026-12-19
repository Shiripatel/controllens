import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.seed import DEMO_PASSWORD  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def login(client, email, pw=DEMO_PASSWORD):
    r = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


@pytest.fixture(scope="module")
def H(client):
    return {"prep": login(client, "shirish@controllens.local"),
            "rev": login(client, "ravi.reviewer@controllens.local"),
            "mgr": login(client, "maya.manager@controllens.local"),
            "admin": login(client, "admin@controllens.local", "Admin#12345")}


def apd01(client, H):
    eng = client.get("/api/engagements", headers=H["prep"]).json()[0]
    cs = client.get(f"/api/engagements/{eng['id']}/controls", headers=H["prep"]).json()
    return next(c for c in cs if c["ref"].startswith("APD-01"))


def test_auth_required(client):
    assert client.get("/api/engagements").status_code == 401


def test_wrong_password_and_lockout(client):
    for _ in range(5):
        assert client.post("/api/auth/login", json={"email": "ravi.reviewer@controllens.local",
                                                    "password": "nope"}).status_code == 401
    r = client.post("/api/auth/login", json={"email": "ravi.reviewer@controllens.local", "password": DEMO_PASSWORD})
    assert r.status_code == 423
    # unlock for the rest of the tests
    from app.db import SessionLocal
    from app.models import User
    with SessionLocal() as db:
        u = db.query(User).filter_by(email="ravi.reviewer@controllens.local").one()
        u.locked_until = None
        db.commit()


def test_full_itgc_flow(client, H):
    c = apd01(client, H)
    cid = c["id"]
    ev = client.get(f"/api/controls/{cid}/evidence", headers=H["prep"]).json()
    assert len(ev) == 4

    # Design Effectiveness agent
    r = client.post(f"/api/controls/{cid}/runs", json={"agent": "design"}, headers=H["prep"])
    assert r.status_code == 202
    run = client.get(f"/api/runs/{r.json()['id']}", headers=H["prep"]).json()
    assert run["status"] == "succeeded", run["error"]
    assert [s["key"] for s in run["steps"]] == ["context", "plan", "evaluate", "guardrails", "conclude"]
    proposed = run["result"]["proposed_conclusion"]

    # Preparer cannot sign before confirming the conclusion
    r = client.post(f"/api/controls/{cid}/signoffs", json={"stage": "design", "kind": "prepare"}, headers=H["prep"])
    assert r.status_code == 409

    # Override without reason is rejected
    r = client.post(f"/api/controls/{cid}/conclusion", headers=H["prep"], json={
        "stage": "design", "run_id": run["id"], "conclusion": {"design": "not_effective", "implementation": "implemented"}})
    assert r.status_code == 422
    r = client.post(f"/api/controls/{cid}/conclusion", headers=H["prep"], json={
        "stage": "design", "run_id": run["id"],
        "conclusion": {"design": "effective", "implementation": "implemented"},
        "rationale": "Policy and walkthrough support all four attributes."})
    assert r.status_code == 200, r.text
    assert client.post(f"/api/controls/{cid}/signoffs", json={"stage": "design", "kind": "prepare"},
                       headers=H["prep"]).status_code == 201

    for role in ("prep", "rev"):
        pending = client.get("/api/me/dashboard", headers=H[role]).json()["reviews"]
        row = next(x for x in pending if x["id"] == cid)
        assert row["stage"] == "design" and row["submitted"]
        assert row["for_review"] == (role == "rev")

    # Preparer cannot review own work (SoD) - manager prepared? no: prep did; manager role ok but test prep
    r = client.post(f"/api/controls/{cid}/signoffs", json={"stage": "design", "kind": "review"}, headers=H["prep"])
    assert r.status_code == 403
    # Open review note blocks review
    n = client.post(f"/api/controls/{cid}/notes", json={"stage": "design", "text": "Add walkthrough date"},
                    headers=H["rev"]).json()
    assert client.post(f"/api/controls/{cid}/signoffs", json={"stage": "design", "kind": "review"},
                       headers=H["rev"]).status_code == 409
    assert client.patch(f"/api/notes/{n['id']}", json={"status": "closed"}, headers=H["prep"]).status_code == 403
    assert client.patch(f"/api/notes/{n['id']}", json={"status": "closed"}, headers=H["rev"]).status_code == 200
    r = client.post(f"/api/controls/{cid}/signoffs", json={"stage": "design", "kind": "review"}, headers=H["rev"])
    assert r.status_code == 201 and r.json()["status"] == "design_reviewed"

    assert not any(x["id"] == cid for x in client.get(
        "/api/me/dashboard", headers=H["rev"]).json()["reviews"])
    # OE without sample fails cleanly
    r = client.post(f"/api/controls/{cid}/runs", json={"agent": "operating"}, headers=H["prep"])
    run = client.get(f"/api/runs/{r.json()['id']}", headers=H["prep"]).json()
    assert run["status"] == "failed" and "sample" in run["error"].lower()

    # Sampling: event-driven, moderate -> 25, population 8 -> test all
    pop = next(e for e in ev if e["purpose"] == "population")
    s = client.post(f"/api/controls/{cid}/sampling", json={"population_evidence_id": pop["id"], "seed": 42},
                    headers=H["prep"]).json()
    assert s["population_size"] == 8 and s["sample_size"] == 8 and s["method"] == "all_items"

    r = client.post(f"/api/controls/{cid}/runs", json={"agent": "operating"}, headers=H["prep"])
    run = client.get(f"/api/runs/{r.json()['id']}", headers=H["prep"]).json()
    assert run["status"] == "succeeded", run["error"]
    assert run["result"]["proposed_conclusion"]["operating"] == "not_operating_effectively"
    xs = client.get(f"/api/controls/{cid}/exceptions", headers=H["prep"]).json()
    assert xs and all("EGARCIA" in x["sample_item"] for x in xs)

    # Reviewer agent raises notes
    r = client.post(f"/api/controls/{cid}/runs", json={"agent": "reviewer"}, headers=H["rev"])
    rr = client.get(f"/api/runs/{r.json()['id']}", headers=H["rev"]).json()
    assert rr["status"] == "succeeded", rr["error"]
    texts = [n["text"] for n in client.get(f"/api/controls/{cid}/notes", headers=H["rev"]).json()]
    assert any("Operating conclusion has not been confirmed" in t for t in texts)

    # Evidence change revokes Design sign-offs
    up = client.post(f"/api/controls/{cid}/evidence", headers=H["prep"],
                     files={"file": ("extra.txt", b"Additional design note", "text/plain")},
                     data={"purpose": "design"})
    assert up.status_code == 201
    ctl = client.get(f"/api/controls/{cid}", headers=H["prep"]).json()
    assert ctl["status"] == "design_in_progress"
    assert all(s["revoked"] for s in ctl["signoffs"])

    # Duplicate upload blocked, bad file type blocked
    assert client.post(f"/api/controls/{cid}/evidence", headers=H["prep"],
                       files={"file": ("extra.txt", b"Additional design note", "text/plain")},
                       data={"purpose": "design"}).status_code == 409
    assert client.post(f"/api/controls/{cid}/evidence", headers=H["prep"],
                       files={"file": ("x.exe", b"MZ", "application/octet-stream")}).status_code == 415


def test_optimistic_locking(client, H):
    c = client.get(f"/api/controls/{apd01(client, H)['id']}", headers=H["prep"]).json()
    ok = client.patch(f"/api/controls/{c['id']}", json={"row_version": c["row_version"], "risk_rating": "High"},
                      headers=H["prep"])
    assert ok.status_code == 200
    stale = client.patch(f"/api/controls/{c['id']}", json={"row_version": c["row_version"], "risk_rating": "Low"},
                         headers=H["prep"])
    assert stale.status_code == 409


def test_sample_size_override_rules(client, H):
    eng = client.get("/api/engagements", headers=H["prep"]).json()[0]
    cs = client.get(f"/api/engagements/{eng['id']}/controls", headers=H["prep"]).json()
    c = next(x for x in cs if x["ref"].startswith("APD-02"))
    pop = "user,term_date\n" + "\n".join(f"U{i},2026-0{1 + i % 9}-10" for i in range(60))
    e = client.post(f"/api/controls/{c['id']}/evidence", headers=H["prep"],
                    files={"file": ("terms.csv", pop.encode(), "text/csv")}, data={"purpose": "population"}).json()
    s = client.post(f"/api/controls/{c['id']}/sampling", json={"population_evidence_id": e["id"], "seed": 7},
                    headers=H["prep"]).json()
    assert s["sample_size"] == 25 and s["method"] == "random"
    # same seed -> same selection (repeatable)
    s2 = client.post(f"/api/controls/{c['id']}/sampling", json={"population_evidence_id": e["id"], "seed": 7},
                     headers=H["prep"]).json()
    assert [i["index"] for i in s["items"]] == [i["index"] for i in s2["items"]]
    assert client.post(f"/api/controls/{c['id']}/sampling", headers=H["prep"], json={
        "population_evidence_id": e["id"], "override_size": 10, "override_reason": "reliance on prior year"}).status_code == 403
    assert client.post(f"/api/controls/{c['id']}/sampling", headers=H["rev"], json={
        "population_evidence_id": e["id"], "override_size": 10, "override_reason": "short"}).status_code == 422


def test_roles(client, H):
    assert client.post("/api/engagements", headers=H["prep"], json={
        "name": "x", "client": "y", "period_start": "2026-01-01", "period_end": "2026-12-31"}).status_code == 403
    assert client.post("/api/users", headers=H["mgr"], json={
        "email": "a@b.co", "name": "A", "role": "viewer", "password": "Abcdefgh12"}).status_code == 403
    assert client.post("/api/users", headers=H["admin"], json={
        "email": "a@b.co", "name": "A", "role": "viewer", "password": "weak"}).status_code == 422


def test_audit_chain_and_tamper_detection(client, H):
    v = client.get("/api/audit/verify", headers=H["mgr"]).json()
    assert v["valid"] and v["checked"] > 10
    from app.db import SessionLocal
    from app.models import AuditLog
    with SessionLocal() as db:
        row = db.query(AuditLog).order_by(AuditLog.id).offset(3).first()
        row.details = {"tampered": True}
        db.commit()
    v = client.get("/api/audit/verify", headers=H["mgr"]).json()
    assert not v["valid"] and v["broken_at_id"] is not None


@pytest.mark.parametrize("role", ["prep", "rev", "mgr"])
def test_dashboard_controls(client, H, role):
    response = client.get("/api/me/work", headers=H[role])
    assert response.status_code == 200
    controls = response.json()["controls"]
    assert len({c["id"] for c in controls}) == len(controls)
    assert all(c["domain"] and isinstance(c["mine"], bool) for c in controls)
    if role == "prep":
        assert apd01(client, H)["id"] in {c["id"] for c in controls}



def test_matrix_readiness_rechecked(client, H):
    headers = H["prep"]
    rows = client.get("/api/me/work", headers=headers).json()["controls"]
    blocked = next(c for c in rows if not c["files"] and not c["signed"])
    assert blocked["blockers"]["design"] == "Attach supporting evidence"
    url = f"/api/controls/{blocked['id']}/runs"
    before = client.get(url, headers=headers).json()
    response = client.post(url, headers=headers, json={"agent": "design", "matrix": True})
    assert response.status_code == 409
    assert client.get(url, headers=headers).json() == before


def test_nist_library(client, H):
    assert client.get("/api/library/nist").status_code == 401
    h = H["prep"]
    catalog = client.get("/api/library/nist", headers=h).json()
    assert len({c["ref"] for c in catalog}) == 1014
    assert len({c["domain"] for c in catalog}) == 20
    assert all(c["statement"] and c["assessment-objective"] for c in catalog)
    eid = client.get("/api/engagements", headers=h).json()[0]["id"]
    url = f"/api/engagements/{eid}/controls/from-nist"
    body = dict(ref="AC-2", frequency="Event-driven", risk_rating="High", nature="Manual",
                risk="Excessive access", activity="Manager authorizes account creation",
                criteria="Approval precedes creation\nRole matches approval", evidence="Access ticket")
    for bad in ({"ref": "AC-9999"}, {"system_id": -999}, {"criteria": " "}):
        assert client.post(url, headers=h, json=body | bad).status_code == 422
    result = client.post(url, headers=h, json=body)
    assert result.status_code == 201, result.text
    assert result.json()["status"] == "not_started"
    assert client.post(url, headers=h, json=body).status_code == 409



def test_itgc_expansion(client, H):
    rows = client.get("/api/library", headers=H["prep"]).json()["controls"]
    assert len({r["ref"] for r in rows}) == len(rows) == 36
    assert all(r["attributes"] and r["expected_evidence"] and r["design_procedures"]
               and r["operating_procedures"] for r in rows)
    eid = apd01(client, H)["engagement_id"]
    response = client.post(f"/api/engagements/{eid}/controls/from-library",
                           headers=H["prep"], json={"refs": ["PC-06", "CO-05"]})
    assert response.status_code == 201 and len(response.json()) == 2


def test_request_dashboard(client, H):
    assert client.get("/api/me/dashboard").status_code == 401
    h = H["prep"]
    cid = apd01(client, H)["id"]
    for due in (None, "2026-01-03"):
        result = client.post(f"/api/controls/{cid}/requests", headers=h,
                             json={"title": "Approval log", "due_date": due})
        assert result.status_code == 201
        rid = result.json()["id"]
        rows = client.get("/api/me/dashboard", headers=h).json()["requests"]
        assert any(x["request_id"] == rid and x["due"] == due for x in rows)


def test_agent_document_scope(client, H):
    h = H["prep"]
    c = apd01(client, H)
    root = f"/api/controls/{c['id']}"
    docs = client.get(root + "/evidence", headers=h).json()
    policy = next(d["id"] for d in docs if d["purpose"] == "design")
    pop = next(d["id"] for d in docs if d["purpose"] == "population")

    def submit(ids, agent="design"):
        return client.post(root + "/runs", headers=h, json={"agent": agent, "evidence_ids": ids})

    for invalid in ([], [pop], [policy, policy], [policy, -100]):
        assert submit(invalid).status_code == 422
    assert submit([policy], "reviewer").status_code == 409
    other = next(row for row in client.get(f"/api/engagements/{c['engagement_id']}/controls",
                                          headers=h).json() if row["id"] != c["id"])
    assert client.post(f"/api/controls/{other['id']}/runs", headers=h,
                       json={"agent": "design", "evidence_ids": [policy]}).status_code == 422
    queued = submit([policy])
    assert queued.status_code == 202 and queued.json()["evidence_ids"] == [policy]
    run = client.get(f"/api/runs/{queued.json()['id']}", headers=h).json()
    assert run["status"] == "succeeded"
    assert [d["id"] for d in run["steps"][0]["output"]["evidence_files"]] == [f"E{policy}"]


def test_agent_setup(client,H):
    h = H["prep"]
    root = "/api/controls/" + str(apd01(client,H)["id"])
    before = client.get(root, headers=h).json()
    draft = client.post(root+"/suggest-plan",headers=h,json={"description":"Access approval","stage":"design"})
    assert draft.status_code == 200, draft.text
    assert draft.json()["provider"] == "mock"
    assert all(draft.json()[key] for key in ("attributes","risks","procedures"))
    assert client.get(root,headers=h).json()["row_version"] == before["row_version"]
    plan = ["Inspect business owner approval", "Verify approval timing", "Trace to granted profile"]
    updated = client.patch(root,headers=h,json={"row_version":before["row_version"],"design_procedures":plan})
    assert updated.status_code == 200
    assert client.post(root+"/runs",headers=h,json={"agent":"design","confirmed_version":before["row_version"]}).status_code == 409
    run = client.post(root+"/runs",headers=h,json={"agent":"design","confirmed_version":updated.json()["row_version"]})
    assert run.status_code == 202
    result = client.get("/api/runs/"+str(run.json()["id"]),headers=h).json()
    assert result["steps"][1]["output"]["attributes"][0]["procedures"] == plan



def test_passage_retrieval():
    from types import SimpleNamespace
    from app.agents.design_plan import passages
    text = "[page 1]\n" + ("unrelated text " * 5000) + "\n[page 2]\nAuthorization required."
    hit = passages(SimpleNamespace(extracted_text=text), "Authorization")
    assert hit[0]["location"].startswith("page 2")
    assert "Authorization" in hit[0]["text"] and "unrelated" not in hit[0]["text"]


def test_approved_design_plan(client, H):
    h = H["prep"]
    root = f"/api/controls/{apd01(client,H)['id']}"
    ids = [e["id"] for e in client.get(root+"/evidence",headers=h).json() if e["purpose"]=="design"]
    plan = client.post(root+"/design-plan", headers=h, json={"evidence_ids":ids}).json()
    body = {"agent":"design","approval":plan,"evidence_ids":ids,"confirmed_version":plan["version"]}
    for row in plan["rows"]:
        row["evidence_ids"] = [ids[0]]
        row["procedures"] = ["Check approved procedure"]
    assert client.post(root+"/runs", headers=h, json={**body,"approval":dict(plan,fingerprint="stale")}).status_code==409
    plan["rows"][0]["evidence_ids"] = []
    assert client.post(root+"/runs", headers=h, json=body).status_code==422
    plan["rows"][0]["evidence_ids"] = [-1]
    assert client.post(root+"/runs", headers=h, json=body).status_code==422
    plan["rows"][0]["evidence_ids"] = [ids[0]]
    r = client.post(root+"/runs", headers=h, json=body)
    assert r.status_code == 202,r.text
    run = client.get(f"/api/runs/{r.json()['id']}", headers=h).json()
    assert run["status"]=="succeeded", run["error"]
    assert run["result"]["plan"]["attributes"][0]["procedures"]==["Check approved procedure"]
    assert run["result"]["proposed_conclusion"]["design"] == "insufficient_evidence"
    for a in run["result"]["evaluation"]["attribute_results"]:
        assert all(q["evidence_id"] == f"E{ids[0]}" for q in a["citations"])
    assert "Check approved procedure" in client.get(root+"/workpaper.html",headers=h).text



def test_ingestion_report_and_population_guard(client, H):
    h = H["prep"]
    root = f"/api/controls/{apd01(client, H)['id']}"
    r = client.post(root+"/evidence", files={"file":("invalid.csv", b"uid,uid\n1,2", "text/csv")},
                    data={"purpose":"population"}, headers=h)
    assert r.status_code == 201
    assert r.json()["extraction_report"]["invalid_table"]
    assert client.post(root+"/sampling", headers=h,
                       json={"population_evidence_id": r.json()["id"]}).status_code == 422
    stored = client.get(root+"/evidence", headers=h).json()
    assert next(x for x in stored if x["id"] == r.json()["id"])["extraction_report"]["warnings"]



def test_source_map_receipt(client, H):
    from hashlib import sha256
    h = H["prep"]
    c = apd01(client, H)
    payload = b"Approval before provisioning.\n" * 90
    r = client.post(f"/api/controls/{c['id']}/evidence",headers=h,
                    files={"file":("procedure.txt",payload,"text/plain")}, data={"purpose":"design"})
    assert r.status_code == 201
    url = f"/api/evidence/{r.json()['id']}/source-map"
    assert client.get(url).status_code == 401
    data = client.get(url,headers=h).json()
    digest = sha256(payload).hexdigest()
    assert data["key"] == f"{c['engagement_id']}/{c['id']}/{digest[:16]}_procedure.txt"
    assert data["sha256"] == digest and len(data["windows"]) > 1
    assert data == client.get(url,headers=h).json()
    for window in data["windows"]:
        assert window["text"] == payload.decode()[window["start"]-1:window["end"]]
