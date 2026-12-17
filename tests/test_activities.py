import app as app_module


CHESS = "Chess Club"
SOCCER = "Soccer Team"
NEW_EMAIL = "new.student@mergington.edu"
EXISTING_EMAIL = "michael@mergington.edu"
UNKNOWN_ACTIVITY = "Underwater Basket Weaving"


def test_root_redirects_to_static_index(client):
    # Arrange
    # (no setup needed)

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_all_activities(client):
    # Arrange
    expected_names = set(app_module.activities)

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert set(response.json()) == expected_names


def test_get_activities_includes_expected_fields(client):
    # Arrange
    expected_fields = {"description", "schedule", "max_participants", "participants"}

    # Act
    response = client.get("/activities")

    # Assert
    assert expected_fields <= set(response.json()[CHESS])


def test_signup_adds_student_to_participants(client):
    # Arrange
    before = list(app_module.activities[SOCCER]["participants"])

    # Act
    response = client.post(f"/activities/{SOCCER}/signup", params={"email": NEW_EMAIL})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {NEW_EMAIL} for {SOCCER}"}
    assert app_module.activities[SOCCER]["participants"] == before + [NEW_EMAIL]


def test_signup_unknown_activity_returns_404(client):
    # Arrange
    # (UNKNOWN_ACTIVITY is not in the activities dict)

    # Act
    response = client.post(f"/activities/{UNKNOWN_ACTIVITY}/signup", params={"email": NEW_EMAIL})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_duplicate_returns_400_and_does_not_add_again(client):
    # Arrange
    before = list(app_module.activities[CHESS]["participants"])

    # Act
    response = client.post(f"/activities/{CHESS}/signup", params={"email": EXISTING_EMAIL})

    # Assert
    assert response.status_code == 400
    assert app_module.activities[CHESS]["participants"] == before


def test_signup_over_max_participants_is_currently_allowed(client):
    # Arrange
    # Characterization test: the app has no capacity check. Fill Chess Club to its max.
    activity = app_module.activities[CHESS]
    while len(activity["participants"]) < activity["max_participants"]:
        activity["participants"].append(f"filler{len(activity['participants'])}@mergington.edu")

    # Act
    response = client.post(f"/activities/{CHESS}/signup", params={"email": NEW_EMAIL})

    # Assert
    assert response.status_code == 200
    assert len(activity["participants"]) > activity["max_participants"]


def test_unregister_removes_student(client):
    # Arrange
    assert EXISTING_EMAIL in app_module.activities[CHESS]["participants"]

    # Act
    response = client.delete(f"/activities/{CHESS}/participants", params={"email": EXISTING_EMAIL})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {EXISTING_EMAIL} from {CHESS}"}
    assert EXISTING_EMAIL not in app_module.activities[CHESS]["participants"]


def test_unregister_unknown_activity_returns_404(client):
    # Arrange
    # (UNKNOWN_ACTIVITY is not in the activities dict)

    # Act
    response = client.delete(f"/activities/{UNKNOWN_ACTIVITY}/participants", params={"email": EXISTING_EMAIL})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_non_participant_returns_404(client):
    # Arrange
    assert NEW_EMAIL not in app_module.activities[CHESS]["participants"]

    # Act
    response = client.delete(f"/activities/{CHESS}/participants", params={"email": NEW_EMAIL})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
