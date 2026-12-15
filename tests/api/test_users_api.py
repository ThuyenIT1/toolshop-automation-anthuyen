import pytest

from conftest import new_email, register_user, strong_password

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_register_empty_body_returns_422_with_field_errors(api):
    """Goal: server-side validation. Precondition: none.
    Expected: 422 and error lists for 'email' and 'password'."""
    response = api.post("/users/register", data={})
    assert response.status == 422, response.text()
    errors = response.json()
    assert "email" in errors and "password" in errors, errors


def test_register_response_does_not_expose_password(api):
    """Goal: ensure registration response does not expose the password."""
    email = new_email()
    password = strong_password()

    response = register_user(api, email, password)
    assert response.status == 201, response.text()

    body = response.json()
    assert "password" not in body, (
        f"the response returns the password field: {body.get('password')!r}"
    )


def test_login_with_own_account_returns_bearer_token(api, test_user):
    """Goal: POST /users/login gives a token to a registered user.
    Precondition: the group's own account (fixture test_user).
    Expected: 200, token_type "bearer" and a non-empty access_token."""
    response = api.post(
        "/users/login",
        data={
            "email": test_user["email"],
            "password": test_user["password"],
        },
    )
    assert response.status == 200, response.text()
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and body["access_token"]


def test_users_me_with_token_returns_own_profile(api, auth_headers, test_user):
    """Goal: bearer token grants access. Precondition: user registered by the fixture.
    Expected: 200 and the same email."""
    response = api.get("/users/me", headers=auth_headers)
    assert response.status == 200, response.text()
    assert response.json()["email"] == test_user["email"]