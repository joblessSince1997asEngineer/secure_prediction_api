import secrets

def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == (
        "Secure Prediction API is running. Go to /docs for documentation."
    )

def test_signup(client):
    username = f"testuser1_{secrets.token_hex(4)}"
    response = client.post(
        "/signup", 
        json={"username": username, "password": "testpass123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "api_key" in data
    assert data["username"] == username

def test_signup_duplicate(client):
    username = f"duplicate_{secrets.token_hex(4)}"
    payload = {"username": username, "password": "testpass123"}
    
    client.post("/signup", json=payload)
    response = client.post("/signup", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Username already exists"

def test_predict_no_key(client):
    response = client.post(
        "/predict",
        json={"study_hours": 10, "attendance": 85, "prev_grade": 70},
    )
    assert response.status_code == 401

def test_predict_invalid_key(client):
    username = f"testpredict_{secrets.token_hex(4)}"
    signup_resp = client.post(
        "/signup", 
        json={"username": username, "password": "testpass123"}
    )
    api_key = signup_resp.json()["api_key"]

    invalid_key = api_key[:-1] + "x"
    response = client.post(
        "/predict",
        headers={"X-API-Key": invalid_key},
        json={"study_hours": 10, "attendance": 85, "prev_grade": 70},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Invalid API Key"

def test_predict_invalid_input(client):
    username = f"validuser_{secrets.token_hex(4)}"
    signup_resp = client.post(
        "/signup", 
        json={"username": username, "password": "testpass123"}
    )
    api_key = signup_resp.json()["api_key"]

    response = client.post(
        "/predict",
        headers={"X-API-Key": api_key},
        json={"study_hours": 100, "attendance": 85, "prev_grade": 70},
    )
    # Validation is now handled by Pydantic, which returns 422 Unprocessable Entity
    assert response.status_code == 422

def test_predict_valid(client):
    username = f"validuser2_{secrets.token_hex(4)}"
    signup_resp = client.post(
        "/signup", 
        json={"username": username, "password": "testpass123"}
    )
    api_key = signup_resp.json()["api_key"]

    response = client.post(
        "/predict",
        headers={"X-API-Key": api_key},
        json={"study_hours": 10, "attendance": 85, "prev_grade": 70},
    )
    assert response.status_code == 200
    assert "prediction" in response.json()
def test_rate_limiting(client):
    username = f"ratelimit_{secrets.token_hex(4)}"
    signup_resp = client.post(
        "/signup", 
        json={"username": username, "password": "testpass123"}
    )
    api_key = signup_resp.json()["api_key"]

    headers = {"X-API-Key": api_key}
    payload = {"study_hours": 10, "attendance": 85, "prev_grade": 70}

    # First request should succeed
    response1 = client.post("/predict", headers=headers, json=payload)
    assert response1.status_code == 200

    # Immediate second request should be blocked
    response2 = client.post("/predict", headers=headers, json=payload)
    assert response2.status_code == 429
    assert response2.json()["detail"] == "Too Many Requests"
    assert "Retry-After" in response2.headers