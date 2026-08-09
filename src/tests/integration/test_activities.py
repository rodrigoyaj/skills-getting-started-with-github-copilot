"""Integration tests for FastAPI endpoints using AAA (Arrange-Act-Assert) pattern."""

import pytest
from fastapi.testclient import TestClient


class TestGetActivities:
    """Tests for GET /activities endpoint."""

    def test_get_activities_returns_all_activities(self, client: TestClient, fresh_activities):
        """
        Test that GET /activities returns all activities.
        
        Arrange: No setup needed, activities are pre-populated in fixture.
        Act: Make GET request to /activities endpoint.
        Assert: Response status is 200 and contains all activities.
        """
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert len(data) == 9  # Should have all 9 activities
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert "Soccer Team" in data

    def test_get_activities_includes_activity_details(self, client: TestClient, fresh_activities):
        """
        Test that activities have required fields.
        
        Arrange: No setup needed.
        Act: Make GET request to /activities endpoint.
        Assert: Each activity has required fields.
        """
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        
        # Check structure of a single activity
        chess_club = data.get("Chess Club")
        assert chess_club is not None
        assert "description" in chess_club
        assert "schedule" in chess_club
        assert "max_participants" in chess_club
        assert "participants" in chess_club
        assert isinstance(chess_club["participants"], list)


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint."""

    def test_signup_new_participant_success(self, client: TestClient, fresh_activities):
        """
        Test successful signup of a new participant.
        
        Arrange: Use a participant email not currently signed up.
        Act: Make POST request to signup endpoint.
        Assert: Response is 200 and participant is added.
        """
        # Arrange
        activity_name = "Chess Club"
        new_email = "newstudent@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Signed up {new_email} for {activity_name}"
        assert new_email in fresh_activities[activity_name]["participants"]

    def test_signup_duplicate_participant_fails(self, client: TestClient, fresh_activities):
        """
        Test that signing up the same participant twice fails.
        
        Arrange: Use a participant already signed up for the activity.
        Act: Make POST request to signup endpoint.
        Assert: Response is 400 with error message.
        """
        # Arrange
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]

    def test_signup_nonexistent_activity_fails(self, client: TestClient, fresh_activities):
        """
        Test that signing up for a nonexistent activity fails.
        
        Arrange: Use an activity name that doesn't exist.
        Act: Make POST request to signup endpoint.
        Assert: Response is 404 with error message.
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "student@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    @pytest.mark.parametrize("activity_name,new_email", [
        ("Programming Class", "alex@mergington.edu"),
        ("Gym Class", "newstudent@mergington.edu"),
        ("Music Band", "performer@mergington.edu"),
    ])
    def test_signup_multiple_activities(self, client: TestClient, fresh_activities, activity_name, new_email):
        """
        Test successful signup for multiple different activities.
        
        Arrange: Use different activities and email addresses.
        Act: Make POST request to signup endpoint.
        Assert: Each signup succeeds.
        """
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # Assert
        assert response.status_code == 200
        assert new_email in fresh_activities[activity_name]["participants"]


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/participants/{email} endpoint."""

    def test_unregister_existing_participant_success(self, client: TestClient, fresh_activities):
        """
        Test successful unregistration of an existing participant.
        
        Arrange: Use a participant already signed up for an activity.
        Act: Make DELETE request to unregister endpoint.
        Assert: Response is 200 and participant is removed.
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )
        
        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Removed {email} from {activity_name}"
        assert email not in fresh_activities[activity_name]["participants"]

    def test_unregister_nonexistent_participant_fails(self, client: TestClient, fresh_activities):
        """
        Test that unregistering a participant not in the activity fails.
        
        Arrange: Use a participant email not in the activity's participant list.
        Act: Make DELETE request to unregister endpoint.
        Assert: Response is 404 with error message.
        """
        # Arrange
        activity_name = "Chess Club"
        email = "notamember@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )
        
        # Assert
        assert response.status_code == 404
        assert "Participant not found" in response.json()["detail"]

    def test_unregister_from_nonexistent_activity_fails(self, client: TestClient, fresh_activities):
        """
        Test that unregistering from a nonexistent activity fails.
        
        Arrange: Use an activity name that doesn't exist.
        Act: Make DELETE request to unregister endpoint.
        Assert: Response is 404 with error message.
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "student@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    @pytest.mark.parametrize("activity_name,email", [
        ("Chess Club", "michael@mergington.edu"),
        ("Programming Class", "emma@mergington.edu"),
        ("Gym Class", "john@mergington.edu"),
    ])
    def test_unregister_multiple_participants(self, client: TestClient, fresh_activities, activity_name, email):
        """
        Test successful unregistration for multiple different activities.
        
        Arrange: Use different activities and participants.
        Act: Make DELETE request to unregister endpoint.
        Assert: Each unregister succeeds.
        """
        # Verify participant is initially enrolled
        assert email in fresh_activities[activity_name]["participants"]
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )
        
        # Assert
        assert response.status_code == 200
        assert email not in fresh_activities[activity_name]["participants"]


class TestActivityLifecycle:
    """Tests for complete activity lifecycle scenarios."""

    def test_signup_then_unregister_participant(self, client: TestClient, fresh_activities):
        """
        Test signup followed by unregister in sequence.
        
        Arrange: Create a signup flow with new participant.
        Act: Sign up, then unregister the same participant.
        Assert: Both operations succeed and state is correct.
        """
        # Arrange
        activity_name = "Tennis Club"
        new_email = "new_tennis_player@mergington.edu"
        
        # Act - Sign up
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        assert signup_response.status_code == 200
        assert new_email in fresh_activities[activity_name]["participants"]
        
        # Act - Unregister
        unregister_response = client.delete(
            f"/activities/{activity_name}/participants/{new_email}"
        )
        
        # Assert
        assert unregister_response.status_code == 200
        assert new_email not in fresh_activities[activity_name]["participants"]

    def test_multiple_signups_and_unregisters(self, client: TestClient, fresh_activities):
        """
        Test multiple signup and unregister operations in sequence.
        
        Arrange: Multiple operations on different participants.
        Act: Perform signup/unregister operations.
        Assert: All operations succeed and state is consistent.
        """
        # Arrange
        activity_name = "Art Studio"
        emails = ["artist1@mergington.edu", "artist2@mergington.edu"]
        
        # Act - Sign up both
        for email in emails:
            response = client.post(
                f"/activities/{activity_name}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Assert - Both are signed up
        assert all(email in fresh_activities[activity_name]["participants"] for email in emails)
        
        # Act - Unregister one
        response = client.delete(
            f"/activities/{activity_name}/participants/{emails[0]}"
        )
        
        # Assert - One removed, one still there
        assert response.status_code == 200
        assert emails[0] not in fresh_activities[activity_name]["participants"]
        assert emails[1] in fresh_activities[activity_name]["participants"]
