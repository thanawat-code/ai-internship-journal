import pytest


def _entry(**overrides):
    base = {
        "title": "VLAN configuration",
        "content": "Today I configured VLAN segmentation on a Cisco switch and "
        "validated network connectivity between devices using Linux tools.",
        "date": "2026-06-01",
        "hours": 6.5,
        "category": "Networking",
        "tags": ["onboarding"],
    }
    base.update(overrides)
    return base


def test_create_journal_generates_ai_enrichment(auth_client):
    resp = auth_client.post("/api/v1/journals", json=_entry())
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["id"]
    assert body["category"] == "Networking"
    # AI stub produces a summary, skills and tags deterministically.
    assert body["summary"]["short_summary"]
    assert body["summary"]["professional_summary"]
    skill_names = {s["name"] for s in body["skills"]}
    assert {"VLAN", "Cisco", "Networking", "Linux"} & skill_names
    tag_names = {t["name"] for t in body["tags"]}
    assert "onboarding" in tag_names  # explicit tag preserved


def test_journal_requires_auth(client):
    assert client.post("/api/v1/journals", json=_entry()).status_code == 401
    assert client.get("/api/v1/journals").status_code == 401


def test_list_and_get_journal(auth_client):
    created = auth_client.post("/api/v1/journals", json=_entry()).json()
    resp = auth_client.get("/api/v1/journals")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["id"] == created["id"]

    resp = auth_client.get(f"/api/v1/journals/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "VLAN configuration"


def test_get_missing_journal(auth_client):
    assert auth_client.get("/api/v1/journals/9999").status_code == 404


def test_update_journal(auth_client):
    created = auth_client.post("/api/v1/journals", json=_entry()).json()
    resp = auth_client.put(
        f"/api/v1/journals/{created['id']}",
        json={"title": "Docker work", "content": "Built Docker images and a CI/CD pipeline."},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["title"] == "Docker work"
    skill_names = {s["name"] for s in body["skills"]}
    assert {"Docker", "CI/CD"} & skill_names


def test_delete_journal(auth_client):
    created = auth_client.post("/api/v1/journals", json=_entry()).json()
    assert auth_client.delete(f"/api/v1/journals/{created['id']}").status_code == 204
    assert auth_client.get(f"/api/v1/journals/{created['id']}").status_code == 404


@pytest.mark.parametrize(
    "query,expected",
    [
        ("category=Networking", 1),
        ("category=DevOps", 0),
        ("search=VLAN", 1),
        ("search=nonexistent", 0),
        ("skill=Cisco", 1),
        ("tag=onboarding", 1),
        ("date_from=2026-06-02", 0),
        ("date_to=2026-06-02", 1),
    ],
)
def test_filters(auth_client, query, expected):
    auth_client.post("/api/v1/journals", json=_entry())
    resp = auth_client.get(f"/api/v1/journals?{query}")
    assert resp.status_code == 200
    assert resp.json()["total"] == expected


def test_pagination(auth_client):
    for i in range(3):
        auth_client.post("/api/v1/journals", json=_entry(title=f"Entry {i}"))
    resp = auth_client.get("/api/v1/journals?page=1&page_size=2")
    data = resp.json()
    assert data["total"] == 3
    assert len(data["items"]) == 2


def test_user_isolation(client, sample_user):
    # User A creates an entry.
    a = client.post("/api/v1/auth/register", json=sample_user).json()
    client.headers.update({"Authorization": f"Bearer {a['tokens']['access_token']}"})
    created = client.post("/api/v1/journals", json=_entry()).json()

    # User B cannot see it.
    b = client.post(
        "/api/v1/auth/register",
        json={**sample_user, "email": "bob@example.com"},
    ).json()
    client.headers.update({"Authorization": f"Bearer {b['tokens']['access_token']}"})
    assert client.get(f"/api/v1/journals/{created['id']}").status_code == 404
    assert client.get("/api/v1/journals").json()["total"] == 0
