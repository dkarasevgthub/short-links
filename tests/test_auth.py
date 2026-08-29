def test_register_and_login(client, registered_user):
    response = client.post(
        "/auth/login",
        data={"username": registered_user["email"],
              "password": registered_user["password"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_with_wrong_password_fails(client, registered_user):
    response = client.post(
        "/auth/login",
        data={"username": registered_user["email"],
              "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_register_duplicate_email_fails(client, registered_user):
    response = client.post(
        "/auth/register",
        json={"email": registered_user["email"],
              "password": "another-password"},
    )
    assert response.status_code == 400
