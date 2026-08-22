from datetime import datetime
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
)


BASE_DIR = Path(__file__).resolve().parent
KEY_DIRECTORY = BASE_DIR / "keys"

PRIVATE_KEY_FILE = KEY_DIRECTORY / "agent_a_private_key.pem"
PUBLIC_KEY_FILE = KEY_DIRECTORY / "agent_a_public_key.pem"

def generate_agent_key_pair():
    KEY_DIRECTORY.mkdir(parents=True, exist_ok=True)

    # Generate Agent A's Ed25519 identity.
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    # Serialize the private key without encryption for this local simulation.
    private_key_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    # Serialize the public key.
    public_key_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    PRIVATE_KEY_FILE.write_bytes(private_key_pem)
    PUBLIC_KEY_FILE.write_bytes(public_key_pem)

    # Restrict the private key to the current Codespace user.
    PRIVATE_KEY_FILE.chmod(0o600)

    return private_key, public_key

def run_key_generation():
    print("=" * 78)
    print("SECURENOVA PROJECT 4 - ED25519 AGENT IDENTITY KEY GENERATION")
    print("=" * 78)

    print("\nGenerating cryptographic identity for Agent A...")

    generate_agent_key_pair()

    private_key_created = PRIVATE_KEY_FILE.exists()
    public_key_created = PUBLIC_KEY_FILE.exists()

    print("\n[KEY GENERATION RESULT]")
    print("Algorithm          : Ed25519")
    print("Identity           : SecureNova Agent A")
    print("Private key file   :", PRIVATE_KEY_FILE.name)
    print("Private key created:", private_key_created)
    print("Private key size   :", PRIVATE_KEY_FILE.stat().st_size, "bytes")
    print("Private key mode   : 600")

    print()
    print("Public key file    :", PUBLIC_KEY_FILE.name)
    print("Public key created :", public_key_created)
    print("Public key size    :", PUBLIC_KEY_FILE.stat().st_size, "bytes")

    print("Timestamp          :", datetime.now().isoformat())

    print("\n" + "=" * 78)
    print("[SECURITY RESULT]")
    print("=" * 78)

    if private_key_created and public_key_created:
        print("PASS - Ed25519 key pair generated successfully.")
        print("Agent A can sign messages with the private key.")
        print("Agent B can verify signatures with the public key.")
        print("Private-key material was not displayed.")
    else:
        print("FAIL - One or more key files were not created.")

    print("=" * 78)


if __name__ == "__main__":
    run_key_generation()