import json
from types import SimpleNamespace

from bson import ObjectId
from django.test import Client

from apps.users.documents import UserDocument, UserRole
from apps.users.repositories import UserRepository
from apps.users.token_repository import UserTokenRepository
from core.permissions import check_department_scope, resolve_department_filter
from core.security import hash_password, verify_password


def _json_post(client: Client, url: str, data: dict, token: str | None = None):
    headers = {"HTTP_AUTHORIZATION": f"Bearer {token}"} if token else {}
    return client.post(url, data=json.dumps(data), content_type="application/json", **headers)


def _json_patch(client: Client, url: str, data: dict, token: str):
    return client.patch(
        url,
        data=json.dumps(data),
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {token}",
    )


def _create_user_and_login(
    client: Client,
    username: str,
    email: str,
    role: UserRole,
    department_id: str | None = None,
    student_id: str | None = None,
    is_active: bool = True,
) -> tuple[str, dict]:
    repo = UserRepository()
    doc = UserDocument(
        username=username,
        email=email,
        password_hash=hash_password("StrongPass123"),
        full_name=f"{username.title()} User",
        role=role,
        department_id=department_id,
        student_id=student_id,
        is_active=is_active,
        is_verified=is_active,
    )
    inserted = repo.insert_one(doc.to_mongo())
    user_id = str(inserted["_id"])
    login_resp = _json_post(
        client, "/api/v1/auth/login/", {"identifier": email, "password": "StrongPass123"}
    )
    return user_id, login_resp.json()["data"]["tokens"]


def test_student_registration_and_duplicate_checks():
    client = Client()
    payload = {
        "username": "alice_stu",
        "email": "alice@university.edu",
        "password": "Password123",
        "full_name": "Alice Johnson",
        "student_id": "UNI-2027-001",
        "year": 2,
    }
    resp = _json_post(client, "/api/v1/auth/register/", payload)
    assert resp.status_code == 201
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["user"]["role"] == "STUDENT"
    assert "password_hash" not in body["data"]["user"]

    # Duplicate email
    dup = _json_post(client, "/api/v1/auth/register/", {**payload, "username": "alice2"})
    assert dup.status_code == 409

    # Weak password
    weak = _json_post(
        client,
        "/api/v1/auth/register/",
        {**payload, "username": "bob", "email": "bob@univ.edu", "student_id": "UNI-2", "password": "abc"},
    )
    assert weak.status_code == 422


def test_password_hashing_and_login_flow():
    hashed = hash_password("MySecret99")
    assert verify_password("MySecret99", hashed) is True
    assert verify_password("WrongPass99", hashed) is False

    client = Client()
    _create_user_and_login(client, "stu1", "stu1@univ.edu", UserRole.STUDENT, student_id="S100")

    bad_login = _json_post(
        client, "/api/v1/auth/login/", {"identifier": "stu1@univ.edu", "password": "wrong"}
    )
    assert bad_login.status_code == 401


def test_jwt_access_refresh_rotation_and_logout():
    client = Client()
    _, tokens = _create_user_and_login(
        client, "stu2", "stu2@univ.edu", UserRole.STUDENT, student_id="S200"
    )

    # Unauthenticated request rejected
    unauth = client.get("/api/v1/users/me/")
    assert unauth.status_code == 401

    # Valid access token
    me = client.get("/api/v1/users/me/", HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    assert me.status_code == 200
    assert me.json()["data"]["user"]["email"] == "stu2@univ.edu"

    # Refresh token rotation
    refreshed = _json_post(client, "/api/v1/auth/refresh/", {"refresh": tokens["refresh"]})
    assert refreshed.status_code == 200
    new_tokens = refreshed.json()["data"]["tokens"]

    # Reusing rotated refresh token is rejected
    reused = _json_post(client, "/api/v1/auth/refresh/", {"refresh": tokens["refresh"]})
    assert reused.status_code == 401

    # Logout revokes the new refresh token
    logout = _json_post(
        client, "/api/v1/auth/logout/", {"refresh": new_tokens["refresh"]}, token=new_tokens["access"]
    )
    assert logout.status_code == 200

    after_logout = _json_post(client, "/api/v1/auth/refresh/", {"refresh": new_tokens["refresh"]})
    assert after_logout.status_code == 401


def test_password_recovery_and_account_activation():
    client = Client()
    user_id, _ = _create_user_and_login(
        client, "stu3", "stu3@univ.edu", UserRole.STUDENT, student_id="S300"
    )

    # Password reset request + confirm
    req = _json_post(client, "/api/v1/auth/password-reset/", {"email": "stu3@univ.edu"})
    assert req.status_code == 200

    # Issue a known token via repository to simulate email link click
    raw_reset = UserTokenRepository().create_token(user_id, purpose="password_reset")
    conf = _json_post(
        client,
        "/api/v1/auth/password-reset/confirm/",
        {"token": raw_reset, "new_password": "NewPassword99"},
    )
    assert conf.status_code == 200

    login_new = _json_post(
        client, "/api/v1/auth/login/", {"identifier": "stu3@univ.edu", "password": "NewPassword99"}
    )
    assert login_new.status_code == 200

    # Account activation
    UserRepository().update_by_id(user_id, {"is_active": False, "is_verified": False})
    raw_act = UserTokenRepository().create_token(user_id, purpose="account_activation")
    act = _json_post(client, "/api/v1/auth/activate/", {"token": raw_act})
    assert act.status_code == 200
    assert UserRepository().find_by_id(user_id)["is_verified"] is True


def test_rbac_department_scoping_and_user_administration():
    client = Client()
    dept_a = str(ObjectId())
    dept_b = str(ObjectId())

    stu_id, stu_tokens = _create_user_and_login(
        client, "stu4", "stu4@univ.edu", UserRole.STUDENT, department_id=dept_a, student_id="S400"
    )
    admin_id, admin_tokens = _create_user_and_login(
        client, "adm1", "adm1@univ.edu", UserRole.ADMIN, department_id=dept_a
    )
    super_id, super_tokens = _create_user_and_login(
        client, "sup1", "sup1@univ.edu", UserRole.SUPERADMIN
    )

    # Department scope helpers
    admin_principal = SimpleNamespace(role="ADMIN", department_id=dept_a)
    super_principal = SimpleNamespace(role="SUPERADMIN", department_id=None)
    assert check_department_scope(admin_principal, dept_a) is True
    assert check_department_scope(admin_principal, dept_b) is False
    assert check_department_scope(super_principal, dept_b) is True
    assert resolve_department_filter(admin_principal, dept_b) == dept_a
    assert resolve_department_filter(super_principal, dept_b) == dept_b

    # Student and Dept Admin blocked from Superadmin user management
    assert client.get("/api/v1/admin/users/", HTTP_AUTHORIZATION=f"Bearer {stu_tokens['access']}").status_code == 403
    assert client.get("/api/v1/admin/users/", HTTP_AUTHORIZATION=f"Bearer {admin_tokens['access']}").status_code == 403

    # Superadmin lists & creates user
    listed = client.get("/api/v1/admin/users/", HTTP_AUTHORIZATION=f"Bearer {super_tokens['access']}")
    assert listed.status_code == 200
    assert listed.json()["meta"]["total"] >= 3

    created = _json_post(
        client,
        "/api/v1/admin/users/",
        {
            "username": "dept_admin_2",
            "email": "adm2@univ.edu",
            "password": "AdminPass123",
            "full_name": "Dept Two Admin",
            "role": "ADMIN",
            "department_id": dept_b,
        },
        token=super_tokens["access"],
    )
    assert created.status_code == 201

    # Suspend & unsuspend student
    susp = _json_post(
        client,
        f"/api/v1/admin/users/{stu_id}/suspend/",
        {"reason": "Misconduct"},
        token=super_tokens["access"],
    )
    assert susp.status_code == 200
    assert susp.json()["data"]["user"]["is_suspended"] is True

    # Suspended student cannot access protected endpoints or log in
    assert client.get("/api/v1/users/me/", HTTP_AUTHORIZATION=f"Bearer {stu_tokens['access']}").status_code == 401
    assert _json_post(
        client, "/api/v1/auth/login/", {"identifier": "stu4@univ.edu", "password": "StrongPass123"}
    ).status_code == 403

    # Self-suspension prevented
    self_susp = _json_post(
        client,
        f"/api/v1/admin/users/{super_id}/suspend/",
        {"reason": "Test"},
        token=super_tokens["access"],
    )
    assert self_susp.status_code == 409

    # Unsuspend restores access
    unsusp = _json_post(
        client, f"/api/v1/admin/users/{stu_id}/unsuspend/", {}, token=super_tokens["access"]
    )
    assert unsusp.status_code == 200

    # Profile updates & password change
    prof_upd = _json_patch(
        client,
        "/api/v1/users/me/",
        {"full_name": "Updated Admin Name", "phone": "+251900000000"},
        token=admin_tokens["access"],
    )
    assert prof_upd.status_code == 200
    assert prof_upd.json()["data"]["user"]["full_name"] == "Updated Admin Name"

    pw_chg = _json_post(
        client,
        "/api/v1/users/me/change-password/",
        {"current_password": "StrongPass123", "new_password": "BrandNewPass123"},
        token=admin_tokens["access"],
    )
    assert pw_chg.status_code == 200
    assert admin_id is not None
