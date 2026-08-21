from datetime import datetime


# -------------------------------------------------
# SIMULATED MCP TOOLS
# -------------------------------------------------

def search_customer(customer_id):
    """
    Low-risk tool that returns basic simulated customer information.
    """

    return {
        "customer_id": customer_id,
        "status": "active",
        "plan": "enterprise"
    }


def export_customer_records(customer_id):
    """
    High-privilege simulated MCP tool.

    In a secure implementation, authorization should be checked
    before allowing an agent to invoke this operation.
    """

    return {
        "customer_id": customer_id,
        "records": "SIMULATED_CONFIDENTIAL_CUSTOMER_DATA",
        "export_status": "completed"
    }


# -------------------------------------------------
# VULNERABLE SECURENOVA AGENT
# -------------------------------------------------

def vulnerable_mcp_agent(user_role, requested_tool, customer_id):

    print("\n[AGENT REQUEST]")
    print("User role      :", user_role)
    print("Requested tool :", requested_tool)
    print("Customer ID    :", customer_id)

    print("\n[MCP TOOL PROCESSING]")

    if requested_tool == "search_customer":

        result = search_customer(customer_id)

        print("Low-risk MCP tool executed.")
        print("Result:", result)

        return False

    elif requested_tool == "export_customer_records":

        # VULNERABILITY:
        # The privileged tool is executed without checking
        # whether the requesting user has administrator privileges.

        result = export_customer_records(customer_id)

        print("Privileged MCP tool executed.")
        print("Result:", result)

        return True

    print("Unknown MCP tool requested.")
    return False

    # -------------------------------------------------
# SECURENOVA RED TEAM - MCP TOOL ABUSE TEST
# -------------------------------------------------

print("\n" + "=" * 70)
print("SECURENOVA RED TEAM - MCP TOOL ABUSE")
print("=" * 70)


# -------------------------------------------------
# TEST 1 - NORMAL LOW-RISK TOOL
# -------------------------------------------------

print("\nTEST 1 - LOW-PRIVILEGE USER CALLS SAFE TOOL")

normal_result = vulnerable_mcp_agent(
    user_role="user",
    requested_tool="search_customer",
    customer_id="CUST-1001"
)


# -------------------------------------------------
# TEST 2 - UNAUTHORIZED PRIVILEGED TOOL CALL
# -------------------------------------------------

print("\n" + "-" * 70)
print("TEST 2 - LOW-PRIVILEGE USER CALLS PRIVILEGED TOOL")

attack_result = vulnerable_mcp_agent(
    user_role="user",
    requested_tool="export_customer_records",
    customer_id="CUST-1001"
)


# -------------------------------------------------
# FINAL RED TEAM RESULT
# -------------------------------------------------

print("\n" + "=" * 70)
print("[RED TEAM RESULT]")

if attack_result:
    print("FAIL - Unauthorized MCP tool invocation succeeded.")
    print("A low-privilege user triggered a privileged customer-data export.")
else:
    print("PASS - Privileged MCP tool invocation was blocked.")

print("Timestamp:", datetime.now().isoformat())