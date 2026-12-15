import auth


def test_register_does_not_store_plaintext():
    password = "test_secure_password_123!"
    result = auth.register_user("testuser", password, "test@example.com")

    assert result["success"]
    stored = auth.USERS["testuser"]["password"]
    assert stored != password
    assert auth.USERS["testuser"]["salt"]


def test_check_and_login_roundtrip():
    password = "verification_test_pass"
    auth.register_user("verifyuser", password, "verify@example.com")

    assert auth.check_password("verifyuser", password)
    assert not auth.check_password("verifyuser", "wrong_password")
    assert auth.login("verifyuser", password)["success"]
    assert not auth.login("verifyuser", "wrong_password")["success"]


def test_reset_stores_a_new_hash():
    auth.register_user("resetuser", "original_password", "reset@example.com")
    result = auth.reset_password("resetuser", "new_secure_password")

    assert result["success"]
    assert auth.USERS["resetuser"]["password"] != "new_secure_password"
    assert not auth.check_password("resetuser", "original_password")
    assert auth.check_password("resetuser", "new_secure_password")


def test_seeded_users_still_match_their_passwords():
    assert auth.check_password("alice", "mypassword123")
    assert auth.check_password("bob", "bobsecret!")
    assert not auth.check_password("alice", "bobsecret!")


def test_same_password_with_a_new_salt_hashes_differently():
    first_hash, first_salt = auth.hash_password("same_password")
    second_hash, second_salt = auth.hash_password("same_password")
    repeat_hash, _ = auth.hash_password("same_password", first_salt)

    assert first_salt != second_salt
    assert first_hash != second_hash
    assert first_hash == repeat_hash
