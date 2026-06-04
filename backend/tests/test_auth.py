def test_register_and_login(client, sample_user):
    resp = client.post("/api/v1/auth/register", json=sample_user)
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["user"]["email"] == sample_user["email"]
    assert "password" not in body["user"]
    assert body["tokens"]["access_token"]
    assert body["tokens"]["refresh_token"]

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": sample_user["email"], "password": sample_user["password"]},
    )
    assert resp.status_code == 200
    assert resp.json()["tokens"]["access_token"]


def test_register_duplicate_email(client, sample_user):
    assert client.post("/api/v1/auth/register", json=sample_user).status_code == 201
    resp = client.post("/api/v1/auth/register", json=sample_user)
    assert resp.status_code == 409


def test_login_wrong_password(client, sample_user):
    client.post("/api/v1/auth/register", json=sample_user)
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": sample_user["email"], "password": "wrongpassword"},
    )
    assert resp.status_code == 401


def test_password_too_short(client, sample_user):
    payload = {**sample_user, "password": "short"}
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 422


def test_refresh_token(client, sample_user):
    resp = client.post("/api/v1/auth/register", json=sample_user)
    refresh = resp.json()["tokens"]["refresh_token"]
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert resp.status_code == 200
    assert resp.json()["access_token"]


def test_refresh_with_access_token_rejected(client, sample_user):
    resp = client.post("/api/v1/auth/register", json=sample_user)
    access = resp.json()["tokens"]["access_token"]
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": access})
    assert resp.status_code == 401


def test_me_requires_auth(client):
    assert client.get("/api/v1/users/me").status_code == 401


def test_me_and_update_profile(auth_client):
    resp = auth_client.get("/api/v1/users/me")
    assert resp.status_code == 200
    assert resp.json()["company"] == "Acme Corp"

    resp = auth_client.patch("/api/v1/users/me", json={"position": "Senior Intern"})
    assert resp.status_code == 200
    assert resp.json()["position"] == "Senior Intern"
