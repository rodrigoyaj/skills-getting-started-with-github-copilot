"""Pytest configuration and fixtures for FastAPI tests."""

import pytest
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# Add src directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent))
from app import app, activities as original_activities


@pytest.fixture
def client():
    """
    Provide a TestClient for making API requests.
    
    This fixture creates a fresh TestClient for each test.
    """
    return TestClient(app)


@pytest.fixture
def reset_activities():
    """
    Reset activities to their initial state before and after each test.
    
    This ensures test isolation and prevents state leakage between tests.
    """
    # Store original state
    original_state = {
        key: {
            "description": activity["description"],
            "schedule": activity["schedule"],
            "max_participants": activity["max_participants"],
            "participants": activity["participants"].copy()
        }
        for key, activity in original_activities.items()
    }
    
    yield
    
    # Restore original state after test
    for activity_name in list(original_activities.keys()):
        original_activities[activity_name]["participants"] = (
            original_state[activity_name]["participants"].copy()
        )


@pytest.fixture
def fresh_activities(reset_activities):
    """
    Provide fresh activities data for each test.
    
    Depends on reset_activities to ensure cleanup after each test.
    """
    return original_activities
