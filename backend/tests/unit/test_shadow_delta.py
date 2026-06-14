from app.services.shadow_service import generate_delta


def test_shadow_delta_only_contains_desired_differences() -> None:
    desired = {
        "gpio": {
            "23": {"state": True},
            "22": {"angle": 90},
        }
    }
    reported = {
        "gpio": {
            "23": {"state": False},
            "22": {"angle": 90},
        }
    }

    assert generate_delta(desired, reported) == {"gpio": {"23": {"state": True}}}
