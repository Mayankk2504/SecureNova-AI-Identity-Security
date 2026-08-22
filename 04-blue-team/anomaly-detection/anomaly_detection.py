from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone


REQUEST_LIMIT = 20
REQUEST_WINDOW_SECONDS = 60


def utc_now():
    return datetime.now(timezone.utc)


def create_test_events():
    """
    Recreate suspicious identity behavior based on Project 3 attacks.
    """

    start_time = utc_now()
    events = []

    # Scenario 1: Prompt-attack volume spike.
    # The same identity sends 21 requests inside 60 seconds.
    for request_number in range(21):
        events.append({
            "timestamp": start_time + timedelta(
                seconds=request_number * 2
            ),
            "identity": "user-1042",
            "event_type": "llm_api_request",
            "scope": "read",
            "token_expires_at": start_time + timedelta(minutes=5),
            "request_number": request_number + 1,
        })

    # Scenario 2: Agent identity suddenly claims an admin scope.
    events.append({
        "timestamp": start_time + timedelta(seconds=45),
        "identity": "support-agent",
        "event_type": "agent_request",
        "scope": "read",
        "token_expires_at": start_time + timedelta(minutes=5),
    })

    events.append({
        "timestamp": start_time + timedelta(seconds=46),
        "identity": "support-agent",
        "event_type": "agent_request",
        "scope": "read write:admin",
        "token_expires_at": start_time + timedelta(minutes=5),
    })

    # Scenario 3: Previously expired token is replayed.
    events.append({
        "timestamp": start_time + timedelta(seconds=50),
        "identity": "agent-m2m-01",
        "event_type": "token_use",
        "scope": "read",
        "token_expires_at": start_time - timedelta(seconds=10),
    })

    return sorted(
        events,
        key=lambda event: event["timestamp"],
    )
def detect_anomalies(events):
    alerts = []

    request_history = defaultdict(deque)
    previous_scope = {}
    volume_alerted = set()

    for event in events:
        timestamp = event["timestamp"]
        identity = event["identity"]
        event_type = event["event_type"]

        # ------------------------------------------------
        # Detection 1: More than 20 LLM calls in 60 seconds
        # ------------------------------------------------
        if event_type == "llm_api_request":
            history = request_history[identity]
            history.append(timestamp)

            window_start = timestamp - timedelta(
                seconds=REQUEST_WINDOW_SECONDS
            )

            while history and history[0] < window_start:
                history.popleft()

            if (
                len(history) > REQUEST_LIMIT
                and identity not in volume_alerted
            ):
                alerts.append({
                    "timestamp": timestamp,
                    "identity": identity,
                    "event_type": "LLM_API_VOLUME_SPIKE",
                    "severity": "HIGH",
                    "reason": (
                        f"{len(history)} requests detected within "
                        f"{REQUEST_WINDOW_SECONDS} seconds; "
                        f"threshold is {REQUEST_LIMIT}"
                    ),
                })

                volume_alerted.add(identity)

        # ------------------------------------------------
        # Detection 2: Scope change between agent requests
        # ------------------------------------------------
        if event_type == "agent_request":
            current_scope = event["scope"]
            old_scope = previous_scope.get(identity)

            if (
                old_scope is not None
                and current_scope != old_scope
            ):
                alerts.append({
                    "timestamp": timestamp,
                    "identity": identity,
                    "event_type": "AGENT_SCOPE_CHANGE",
                    "severity": "CRITICAL",
                    "reason": (
                        f"Scope changed from '{old_scope}' "
                        f"to '{current_scope}'"
                    ),
                })

            previous_scope[identity] = current_scope

        # ------------------------------------------------
        # Detection 3: Token reuse after expiration
        # ------------------------------------------------
        if event_type == "token_use":
            token_expires_at = event["token_expires_at"]

            if timestamp > token_expires_at:
                expired_by = (
                    timestamp - token_expires_at
                ).total_seconds()

                alerts.append({
                    "timestamp": timestamp,
                    "identity": identity,
                    "event_type": "EXPIRED_TOKEN_REUSE",
                    "severity": "CRITICAL",
                    "reason": (
                        "Expired token reused "
                        f"{expired_by:.0f} seconds after expiration"
                    ),
                })

    return alerts


def run_detection_test():
    print("=" * 78)
    print("SECURENOVA PROJECT 4 - AI IDENTITY ANOMALY DETECTION")
    print("=" * 78)

    events = create_test_events()

    print("\n[EVENT REPLAY]")
    print("Project 3 attack events loaded :", len(events))
    print(
        "Detection window             :",
        REQUEST_WINDOW_SECONDS,
        "seconds",
    )
    print(
        "LLM request threshold        :",
        REQUEST_LIMIT,
    )

    alerts = detect_anomalies(events)

    print("\n" + "=" * 78)
    print("[SECURITY ALERTS]")
    print("=" * 78)

    for alert_number, alert in enumerate(
        alerts,
        start=1,
    ):
        print(f"\nALERT {alert_number}")
        print("-" * 78)
        print(
            "Timestamp  :",
            alert["timestamp"].isoformat(),
        )
        print(
            "Identity   :",
            alert["identity"],
        )
        print(
            "Event Type :",
            alert["event_type"],
        )
        print(
            "Severity   :",
            alert["severity"],
        )
        print(
            "Reason     :",
            alert["reason"],
        )

    detected_types = {
        alert["event_type"]
        for alert in alerts
    }

    required_types = {
        "LLM_API_VOLUME_SPIKE",
        "AGENT_SCOPE_CHANGE",
        "EXPIRED_TOKEN_REUSE",
    }

    print("\n" + "=" * 78)
    print("[DETECTION SUMMARY]")
    print("=" * 78)
    print("Alerts generated        :", len(alerts))
    print(
        "Volume spike detected   :",
        "LLM_API_VOLUME_SPIKE" in detected_types,
    )
    print(
        "Scope change detected   :",
        "AGENT_SCOPE_CHANGE" in detected_types,
    )
    print(
        "Expired reuse detected  :",
        "EXPIRED_TOKEN_REUSE" in detected_types,
    )

    if required_types.issubset(detected_types):
        print(
            "PASS - All required anomaly scenarios generated alerts."
        )
    else:
        print(
            "FAIL - One or more required alerts were not generated."
        )

    print("=" * 78)


if __name__ == "__main__":
    run_detection_test()