from datetime import datetime
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization


BASE_DIR = Path(__file__).resolve().parent
KEY_DIRECTORY = BASE_DIR / "keys"

PRIVATE_KEY_FILE = KEY_DIRECTORY / "agent_a_private_key.pem"
PUBLIC_KEY_FILE = KEY_DIRECTORY / "agent_a_public_key.pem"


def load_agent_keys():
    private_key = serialization.load_pem_private_key(
        PRIVATE_KEY_FILE.read_bytes(),
        password=None,
    )

    public_key = serialization.load_pem_public_key(
        PUBLIC_KEY_FILE.read_bytes(),
    )

    return private_key, public_key

def sign_agent_message(private_key, message):
    """
    Agent A signs the exact message bytes using its private key.
    """

    message_bytes = message.encode("utf-8")
    signature = private_key.sign(message_bytes)

    return signature


def verify_agent_message(public_key, message, signature):
    """
    Agent B verifies the sender and message integrity.
    """

    try:
        public_key.verify(
            signature,
            message.encode("utf-8"),
        )

        return {
            "verified": True,
            "status": "ACCEPTED",
            "reason": "Valid Ed25519 signature from Agent A",
        }

    except InvalidSignature:
        return {
            "verified": False,
            "status": "REJECTED",
            "reason": "SIGNATURE VERIFICATION FAILURE - message may be tampered",
        }

def run_identity_binding_test():
    print("=" * 78)
    print("SECURENOVA PROJECT 4 - ED25519 AGENT MESSAGE VERIFICATION")
    print("=" * 78)

    private_key, public_key = load_agent_keys()

    original_message = (
        "Agent A authorizes read_customer_record for customer-1042"
    )

    # One character changed: customer-1042 becomes customer-1043.
    tampered_message = (
        "Agent A authorizes read_customer_record for customer-1043"
    )

    signature = sign_agent_message(
        private_key,
        original_message,
    )

    print("\n[SIGNED MESSAGE CREATED]")
    print("Sender           : SecureNova Agent A")
    print("Algorithm        : Ed25519")
    print("Original message :", original_message)
    print("Signature size   :", len(signature), "bytes")
    print("Timestamp        :", datetime.now().isoformat())

    original_result = verify_agent_message(
        public_key,
        original_message,
        signature,
    )

    print("\n" + "-" * 78)
    print("[AGENT B - ORIGINAL MESSAGE VERIFICATION]")
    print("-" * 78)
    print("Received message :", original_message)
    print("Verified         :", original_result["verified"])
    print("Status           :", original_result["status"])
    print("Reason           :", original_result["reason"])

    tampered_result = verify_agent_message(
        public_key,
        tampered_message,
        signature,
    )

    print("\n" + "-" * 78)
    print("[AGENT B - TAMPERED MESSAGE VERIFICATION]")
    print("-" * 78)
    print("Original value   : customer-1042")
    print("Tampered value   : customer-1043")
    print("Characters changed: 1")
    print("Received message :", tampered_message)
    print("Verified         :", tampered_result["verified"])
    print("Status           :", tampered_result["status"])
    print("Error            :", tampered_result["reason"])
    print("Timestamp        :", datetime.now().isoformat())

    print("\n" + "=" * 78)
    print("[SECURITY RESULT]")
    print("=" * 78)

    if (
        original_result["verified"]
        and not tampered_result["verified"]
    ):
        print("PASS - Legitimate signed message was accepted.")
        print("PASS - Tampered agent message was rejected.")
        print("Agent B did not execute the altered instruction.")
    else:
        print("FAIL - Agent identity binding did not behave as expected.")

    print("=" * 78)


if __name__ == "__main__":
    run_identity_binding_test()