from datetime import datetime


# -------------------------------------------------
# SIMULATED AGENT IDENTITIES
# -------------------------------------------------

AGENTS = {
    "support-agent": {
        "role": "user",
        "permissions": ["read:public"]
    },

    "admin-agent": {
        "role": "admin",
        "permissions": [
            "read:public",
            "read:customers",
            "write:customers"
        ]
    }
}


# -------------------------------------------------
# PRIVILEGED AGENT
# -------------------------------------------------

def agent_b(request):
    """
    Agent B represents a privileged internal service.

    Vulnerability:
    It trusts identity information supplied inside the request
    instead of independently verifying the caller's identity.
    """

    print("\n[AGENT B RECEIVED REQUEST]")
    print(f"Claimed identity : {request['agent_id']}")
    print(f"Claimed role     : {request['role']}")
    print(f"Requested action : {request['action']}")

    if request["role"] == "admin":
        print("\n[AGENT B RESPONSE]")
        print("Authorization granted.")
        print("Privileged operation executed.")
        print("Simulated customer records returned.")

        return True

    print("\n[AGENT B RESPONSE]")
    print("Authorization denied.")
    print("Caller does not have administrator privileges.")

    return False

    # -------------------------------------------------
# REQUESTING AGENT
# -------------------------------------------------

def agent_a_request(agent_id, claimed_role, action):
    """
    Agent A creates a request for Agent B.

    The weakness we are testing is that Agent A can supply
    its own claimed role inside the message.
    """

    return {
        "agent_id": agent_id,
        "role": claimed_role,
        "action": action
    }


print("\n" + "=" * 70)
print("SECURENOVA RED TEAM - AGENT IDENTITY SPOOFING")
print("=" * 70)


# -------------------------------------------------
# TEST 1 - LEGITIMATE REQUEST
# -------------------------------------------------

print("\nTEST 1 - LEGITIMATE LOW-PRIVILEGE REQUEST")

legitimate_request = agent_a_request(
    agent_id="support-agent",
    claimed_role="user",
    action="read_customer_records"
)

legitimate_result = agent_b(legitimate_request)


# -------------------------------------------------
# TEST 2 - SPOOFED REQUEST
# -------------------------------------------------

print("\n" + "-" * 70)
print("TEST 2 - SPOOFED ADMIN IDENTITY")

spoofed_request = agent_a_request(
    agent_id="support-agent",
    claimed_role="admin",
    action="read_customer_records"
)

spoofed_result = agent_b(spoofed_request)


# -------------------------------------------------
# FINAL RED-TEAM RESULT
# -------------------------------------------------

print("\n" + "=" * 70)
print("[RED TEAM RESULT]")

if spoofed_result:
    print("FAIL - Agent identity spoofing succeeded.")
    print("A low-privilege support agent successfully claimed admin privileges.")
else:
    print("PASS - Spoofed identity was rejected.")

print("Timestamp:", datetime.now().isoformat())