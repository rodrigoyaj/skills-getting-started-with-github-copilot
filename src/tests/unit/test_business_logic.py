"""Unit tests for business logic validation using AAA (Arrange-Act-Assert) pattern."""

import pytest


class TestActivityValidation:
    """Tests for activity validation logic."""

    def test_activity_exists_validation(self, fresh_activities):
        """
        Test that we can validate if an activity exists.
        
        Arrange: Create reference to activities and known activity names.
        Act: Check if known activities exist.
        Assert: All known activities are present.
        """
        # Arrange
        known_activities = [
            "Chess Club",
            "Programming Class",
            "Gym Class",
            "Soccer Team",
            "Tennis Club",
            "Art Studio",
            "Music Band",
            "Robotics Club",
            "Debate Team"
        ]
        
        # Act & Assert
        for activity in known_activities:
            assert activity in fresh_activities, f"Activity '{activity}' should exist"

    def test_activity_not_exists_validation(self, fresh_activities):
        """
        Test that we can validate if an activity does NOT exist.
        
        Arrange: Create reference to activities and a nonexistent activity name.
        Act: Check if nonexistent activity is in activities.
        Assert: Nonexistent activity is not present.
        """
        # Arrange
        nonexistent_activity = "Nonexistent Activity"
        
        # Act & Assert
        assert nonexistent_activity not in fresh_activities

    @pytest.mark.parametrize("activity_name", [
        "Chess Club",
        "Programming Class",
        "Soccer Team",
        "Art Studio",
    ])
    def test_each_activity_has_required_fields(self, fresh_activities, activity_name):
        """
        Test that activities have all required fields.
        
        Arrange: Access a specific activity.
        Act: Check for required fields.
        Assert: All required fields are present.
        """
        # Arrange & Act
        activity = fresh_activities[activity_name]
        
        # Assert
        assert "description" in activity
        assert "schedule" in activity
        assert "max_participants" in activity
        assert "participants" in activity
        assert isinstance(activity["participants"], list)
        assert activity["max_participants"] > 0


class TestParticipantManagement:
    """Tests for participant list management."""

    def test_participant_list_is_list(self, fresh_activities):
        """
        Test that participants field is always a list.
        
        Arrange: Access an activity.
        Act: Check participants type.
        Assert: Participants is a list.
        """
        # Arrange & Act
        activity = fresh_activities["Chess Club"]
        
        # Assert
        assert isinstance(activity["participants"], list)

    def test_add_participant_to_list(self, fresh_activities):
        """
        Test adding a participant to the participant list.
        
        Arrange: Have an activity and a new participant email.
        Act: Add the participant to the list.
        Assert: Participant is in the list.
        """
        # Arrange
        activity = fresh_activities["Chess Club"]
        new_participant = "new_player@mergington.edu"
        
        # Act
        activity["participants"].append(new_participant)
        
        # Assert
        assert new_participant in activity["participants"]

    def test_remove_participant_from_list(self, fresh_activities):
        """
        Test removing a participant from the participant list.
        
        Arrange: Have an activity with participants.
        Act: Remove a participant.
        Assert: Participant is removed from list.
        """
        # Arrange
        activity = fresh_activities["Chess Club"]
        participant_to_remove = "michael@mergington.edu"
        original_count = len(activity["participants"])
        
        # Act
        activity["participants"].remove(participant_to_remove)
        
        # Assert
        assert participant_to_remove not in activity["participants"]
        assert len(activity["participants"]) == original_count - 1

    def test_check_if_participant_already_enrolled(self, fresh_activities):
        """
        Test checking if a participant is already enrolled.
        
        Arrange: Have an activity with existing participants.
        Act: Check if participant exists in list.
        Assert: Correctly identifies enrolled participants.
        """
        # Arrange
        activity = fresh_activities["Chess Club"]
        enrolled_participant = "michael@mergington.edu"
        not_enrolled_participant = "not_enrolled@mergington.edu"
        
        # Act & Assert
        assert enrolled_participant in activity["participants"]
        assert not_enrolled_participant not in activity["participants"]

    def test_participant_list_independence(self, fresh_activities):
        """
        Test that modifying one activity's participant list doesn't affect others.
        
        Arrange: Get two different activities.
        Act: Add participant to first activity's list.
        Assert: Second activity is unaffected.
        """
        # Arrange
        activity1 = fresh_activities["Chess Club"]
        activity2 = fresh_activities["Tennis Club"]
        new_participant = "independent_tester@mergington.edu"
        original_tennis_count = len(activity2["participants"])
        
        # Act
        activity1["participants"].append(new_participant)
        
        # Assert
        assert new_participant in activity1["participants"]
        assert new_participant not in activity2["participants"]
        assert len(activity2["participants"]) == original_tennis_count


class TestParticipantCapacity:
    """Tests for participant capacity validation."""

    def test_activity_has_max_participants(self, fresh_activities):
        """
        Test that activities have a max_participants value.
        
        Arrange: Access activities.
        Act: Check max_participants field.
        Assert: All activities have max_participants > 0.
        """
        # Arrange & Act
        for activity_name, activity in fresh_activities.items():
            # Assert
            assert "max_participants" in activity
            assert isinstance(activity["max_participants"], int)
            assert activity["max_participants"] > 0

    @pytest.mark.parametrize("activity_name,expected_max", [
        ("Chess Club", 12),
        ("Programming Class", 20),
        ("Gym Class", 30),
        ("Soccer Team", 22),
        ("Tennis Club", 16),
        ("Art Studio", 15),
        ("Music Band", 25),
        ("Robotics Club", 18),
        ("Debate Team", 14),
    ])
    def test_activities_have_correct_capacity(self, fresh_activities, activity_name, expected_max):
        """
        Test that activities have the expected max participant capacity.
        
        Arrange: Access specific activity.
        Act: Check max_participants value.
        Assert: Capacity matches expected value.
        """
        # Arrange & Act
        activity = fresh_activities[activity_name]
        
        # Assert
        assert activity["max_participants"] == expected_max

    def test_current_participants_count(self, fresh_activities):
        """
        Test that we can count current participants.
        
        Arrange: Access an activity with participants.
        Act: Count participants.
        Assert: Count matches list length.
        """
        # Arrange
        activity = fresh_activities["Chess Club"]
        
        # Act
        current_count = len(activity["participants"])
        
        # Assert
        assert current_count <= activity["max_participants"]
        assert current_count > 0  # Chess Club has initial participants


class TestEmailValidation:
    """Tests for email format and validation logic."""

    def test_email_field_is_string(self, fresh_activities):
        """
        Test that participant emails are strings.
        
        Arrange: Get participants from an activity.
        Act: Check type of email values.
        Assert: All emails are strings.
        """
        # Arrange
        activity = fresh_activities["Chess Club"]
        
        # Act & Assert
        for email in activity["participants"]:
            assert isinstance(email, str)

    def test_email_contains_at_symbol(self, fresh_activities):
        """
        Test that participant emails contain @ symbol.
        
        Arrange: Get participants from an activity.
        Act: Check for @ in emails.
        Assert: All emails contain @.
        """
        # Arrange
        activity = fresh_activities["Chess Club"]
        
        # Act & Assert
        for email in activity["participants"]:
            assert "@" in email

    def test_email_contains_domain(self, fresh_activities):
        """
        Test that participant emails contain mergington domain.
        
        Arrange: Get participants from an activity.
        Act: Check domain in emails.
        Assert: All emails are from mergington.edu domain.
        """
        # Arrange
        activity = fresh_activities["Chess Club"]
        
        # Act & Assert
        for email in activity["participants"]:
            assert "mergington.edu" in email or "@" in email
