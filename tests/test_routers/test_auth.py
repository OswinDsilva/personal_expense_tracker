from fastapi import status


def test_register_user(client):
    response = client.post("/auth/register", json={"username": "test", "password": "test1234"})

    assert response.status_code == status.HTTP_201_CREATED
    assert "access_token" in response.json()


def test_register_subsequent_user_succeeds(client):
    client.post("/auth/register", json={"username": "test", "password": "test1234"})

    response = client.post("/auth/register", json={"username": "test2", "password": "test1234"})

    assert response.status_code == status.HTTP_201_CREATED


def test_login_success(
    client,
):
    client.post("/auth/register", json={"username": "test", "password": "test1234"})

    response = client.post("/auth/login", json={"username": "test", "password": "test1234"})

    assert response.status_code == status.HTTP_200_OK
    assert "access_token" in response.json()


def test_login_with_mixed_case_username_returns_same_user(client):
    register_response = client.post(
        "/auth/register", json={"username": "Alice", "password": "test1234"}
    )
    registered_user = register_response.json()["user"]

    response = client.post(
        "/auth/login", json={"username": "aLiCe", "password": "test1234"}
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["user"] == registered_user
    assert response.json()["user"]["username"] == "alice"


def test_login_wrong_password(client):
    client.post("/auth/register", json={"username": "test", "password": "test1234"})

    response = client.post("/auth/login", json={"username": "test", "password": "wrongpass"})

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_login_nonexistent_user(client):
    response = client.post("/auth/login", json={"username": "test", "password": "wrongpass"})

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_me_with_token(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    assert "username" in response.json()
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_get_me_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
