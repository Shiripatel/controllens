"""Cross-tenant isolation.

The seeded data is organization A. These tests add a second organization, B, and
check that B can neither read nor change anything belonging to A, and that the
few queries which take no engagement id are scoped too.
"""
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.seed import DEMO_PASSWORD  # noqa: E402

B_EMAIL = "admin@otherfirm.local"
B_PASSWORD = "Other#12345"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def login(client, email, pw=DEMO_PASSWORD):
    r = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200, r.text
    return r.json()


def auth(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="module")
def org_b(client):
    """A second tenant with its own admin, created straight in the database."""
    from app.db import SessionLocal
    from app.models import Organization, User
    from app.security import hash_password
    with SessionLocal() as db:
        org = Organization(name="Other Firm LLP", slug="other-firm", kind="in_house")
        db.add(org)
        db.flush()
        db.add(User(org_id=org.id, email=B_EMAIL, name="Other Admin", role="admin",
                    password_hash=hash_password(B_PASSWORD)))
        db.commit()
        return org.id


@pytest.fixture(scope="module")
def A(client):
    """Headers and ids for the seeded organization."""
    out = login(client, "maya.manager@controllens.local")
    h = auth(out["token"])
    eng = client.get("/api/engagements", headers=h).json()[0]
    controls = client.get(f"/api/engagements/{eng['id']}/controls", headers=h).json()
    control = next(c for c in controls if c["files"])
    evidence = client.get(f"/api/controls/{control['id']}/evidence", headers=h).json()
    batch = client.post(f"/api/engagements/{eng['id']}/journals/sample", headers=h).json()
    return {"h": h, "org_id": out["user"]["org_id"], "eng": eng["id"], "control": control["id"],
            "evidence": evidence[0]["id"], "batch": batch["id"],
            "user_id": out["user"]["id"]}


@pytest.fixture(scope="module")
def B(client, org_b):
    out = login(client, B_EMAIL, B_PASSWORD)
    assert out["user"]["org_id"] == org_b
    return {"h": auth(out["token"]), "org_id": org_b}


# ----------------------------------------------------------------- the basics
def test_login_reports_the_organization(client, org_b):
    out = login(client, B_EMAIL, B_PASSWORD)
    assert out["organization"]["slug"] == "other-firm"
    assert out["organization"]["kind"] == "in_house"
    me = client.get("/api/auth/me", headers=auth(out["token"])).json()
    assert me["organization"]["id"] == org_b


def test_seeded_data_belongs_to_one_organization(A, B):
    assert A["org_id"] != B["org_id"]


def test_engagement_list_is_scoped(client, A, B):
    assert client.get("/api/engagements", headers=A["h"]).json()
    assert client.get("/api/engagements", headers=B["h"]).json() == []


# --------------------------------------------------- reading another tenant
@pytest.mark.parametrize("path", [
    "/api/engagements/{eng}",
    "/api/engagements/{eng}/controls",
    "/api/engagements/{eng}/export.csv",
    "/api/engagements/{eng}/journals",
    "/api/engagements/{eng}/requests",
    "/api/controls/{control}",
    "/api/controls/{control}/evidence",
    "/api/controls/{control}/sampling",
    "/api/controls/{control}/runs",
    "/api/controls/{control}/notes",
    "/api/controls/{control}/exceptions",
    "/api/controls/{control}/activity",
    "/api/controls/{control}/workpaper.html",
    "/api/evidence/{evidence}/download",
    "/api/evidence/{evidence}/text",
    "/api/journal-batches/{batch}/entries",
])
def test_reads_across_tenants_are_not_found(client, A, B, routes, path):
    url = path.format(**{k: A[k] for k in ("eng", "control", "evidence", "batch")})
    assert registered(routes, "get", url), f"GET {url} is not a route"
    assert client.get(url, headers=A["h"]).status_code in (200, 201), f"A should reach {url}"
    assert client.get(url, headers=B["h"]).status_code == 404, f"B reached {url}"


# --------------------------------------------------- writing to another tenant
@pytest.fixture(scope="module")
def routes():
    """Templated paths and methods the API actually serves, from its OpenAPI schema."""
    import re
    out = []
    for path, ops in app.openapi()["paths"].items():
        out.append((re.compile(re.sub(r"\{[^}]+\}", "[^/]+", path) + "$"), set(ops)))
    return out


def registered(routes, method: str, url: str) -> bool:
    """Is this a real route? A typo would otherwise 404 and pass the test for free."""
    return any(rx.match(url) and method.lower() in methods for rx, methods in routes)


def test_writes_across_tenants_are_not_found(client, A, B, routes):
    eng, control = A["eng"], A["control"]
    cases = [
        ("patch", f"/api/engagements/{eng}", {"name": "renamed by B"}),
        ("post", f"/api/engagements/{eng}/systems", {"name": "B system"}),
        ("post", f"/api/engagements/{eng}/controls",
         {"ref": "B-01", "domain": "APD", "title": "x", "description": "x",
          "frequency": "Annual", "nature": "Manual"}),
        ("post", f"/api/engagements/{eng}/controls/from-library", {"refs": ["APD-01"]}),
        ("patch", f"/api/controls/{control}", {"row_version": 1, "title": "renamed by B"}),
        ("post", f"/api/controls/{control}/notes", {"stage": "design", "text": "B note"}),
        ("post", f"/api/controls/{control}/conclusion",
         {"stage": "design", "conclusion": {"design": "effective"}}),
        ("post", f"/api/controls/{control}/signoffs", {"stage": "design", "kind": "prepare"}),
        ("post", f"/api/controls/{control}/runs", {"agent": "design"}),
        ("delete", f"/api/controls/{control}", None),
        ("delete", f"/api/evidence/{A['evidence']}", None),
        ("delete", f"/api/journal-batches/{A['batch']}", None),
    ]
    for method, url, body in cases:
        assert registered(routes, method, url), f"{method.upper()} {url} is not a route"
        send = getattr(client, method)
        r = send(url, json=body, headers=B["h"]) if body is not None else send(url, headers=B["h"])
        assert r.status_code == 404, f"B changed {method.upper()} {url} -> {r.status_code}"


def test_other_tenant_data_is_untouched(client, A):
    eng = client.get(f"/api/engagements/{A['eng']}", headers=A["h"]).json()
    assert eng["name"] == "FY2026 SOX ITGC"
    assert client.get(f"/api/controls/{A['control']}", headers=A["h"]).status_code == 200


# ------------------------------------------------------------------- users
def test_user_list_is_scoped(client, A, B):
    a_emails = {u["email"] for u in client.get("/api/users", headers=A["h"]).json()}
    b_emails = {u["email"] for u in client.get("/api/users", headers=B["h"]).json()}
    assert "shirish@controllens.local" in a_emails
    assert not (a_emails & b_emails)
    assert b_emails == {B_EMAIL}


def test_cannot_edit_a_user_in_another_tenant(client, A, B):
    r = client.patch(f"/api/users/{A['user_id']}", json={"name": "owned"}, headers=B["h"])
    assert r.status_code == 404


def test_cannot_add_another_tenants_user_to_an_engagement(client, A, B):
    made = client.post("/api/engagements", headers=B["h"], json={
        "name": "B engagement", "client": "Self", "period_start": "2026-01-01",
        "period_end": "2026-12-31"})
    assert made.status_code == 201, made.text
    assert made.json()["org_id"] == B["org_id"]
    r = client.post(f"/api/engagements/{made.json()['id']}/members",
                    json={"user_id": A["user_id"]}, headers=B["h"])
    assert r.status_code == 404


def test_new_users_join_the_creators_organization(client, B):
    r = client.post("/api/users", headers=B["h"], json={
        "email": "analyst@otherfirm.local", "name": "B Analyst", "role": "preparer",
        "password": "Analyst#12345"})
    assert r.status_code == 201, r.text
    assert r.json()["org_id"] == B["org_id"]


# --------------------------------------------------------------- audit log
def test_audit_log_is_scoped(client, A, B):
    a_rows = client.get("/api/audit", headers=A["h"]).json()
    b_rows = client.get("/api/audit", headers=B["h"]).json()
    assert a_rows and b_rows
    assert not ({r["id"] for r in a_rows} & {r["id"] for r in b_rows})
    assert all(r["engagement_id"] != A["eng"] for r in b_rows)


def test_audit_log_cannot_be_filtered_to_another_tenant(client, A, B):
    assert client.get(f"/api/audit?engagement_id={A['eng']}", headers=B["h"]).status_code == 404


def test_hash_chain_still_verifies_with_organizations(client, A):
    r = client.get("/api/audit/verify", headers=A["h"])
    assert r.status_code == 200, r.text
    assert r.json()["valid"] is True, r.json()


# ------------------------------------------------------------------ tokens
def test_token_stops_working_if_the_user_changes_organization(client, org_b):
    """A token minted for one tenant must not keep working after a move."""
    from app.db import SessionLocal
    from app.models import User
    out = login(client, "ravi.reviewer@controllens.local")
    h = auth(out["token"])
    assert client.get("/api/auth/me", headers=h).status_code == 200
    with SessionLocal() as db:
        u = db.query(User).filter_by(email="ravi.reviewer@controllens.local").one()
        original = u.org_id
        u.org_id = org_b
        db.commit()
    try:
        assert client.get("/api/auth/me", headers=h).status_code == 401
    finally:
        with SessionLocal() as db:
            u = db.query(User).filter_by(email="ravi.reviewer@controllens.local").one()
            u.org_id = original
            db.commit()


def test_a_suspended_organization_is_locked_out(client, org_b):
    from app.db import SessionLocal
    from app.models import Organization
    out = login(client, B_EMAIL, B_PASSWORD)
    h = auth(out["token"])
    with SessionLocal() as db:
        db.get(Organization, org_b).status = "suspended"
        db.commit()
    try:
        assert client.get("/api/engagements", headers=h).status_code == 403
    finally:
        with SessionLocal() as db:
            db.get(Organization, org_b).status = "active"
            db.commit()


# ----------------------------------------------------------------- storage
def test_evidence_is_stored_under_its_organization(client, A):
    from app.db import SessionLocal
    from app.models import Evidence
    with SessionLocal() as db:
        e = db.get(Evidence, A["evidence"])
        assert f"org_{A['org_id']}/" in e.storage_path.replace("\\", "/"), e.storage_path


def test_body_validation_does_not_reveal_other_tenants(client, A, B):
    """A rejected body must look the same whether or not the record exists.

    ControlPatch requires row_version, and FastAPI rejects a body without it before
    the handler runs. That has to be true for a real id and an invented one alike,
    or the status code becomes a way to test whether an id exists.
    """
    real = client.patch(f"/api/controls/{A['control']}", json={"title": "x"}, headers=B["h"])
    fake = client.patch("/api/controls/99999999", json={"title": "x"}, headers=B["h"])
    assert real.status_code == fake.status_code == 422
    # With a valid body, both are simply not found.
    real = client.patch(f"/api/controls/{A['control']}", json={"row_version": 1, "title": "x"},
                        headers=B["h"])
    fake = client.patch("/api/controls/99999999", json={"row_version": 1, "title": "x"},
                        headers=B["h"])
    assert real.status_code == fake.status_code == 404


def test_unknown_api_paths_stay_api_errors(client, A):
    """The built front end is served from the same app; it must not answer /api."""
    r = client.get("/api/not-a-real-route", headers=A["h"])
    assert r.status_code == 404
    assert "text/html" not in r.headers.get("content-type", "")
