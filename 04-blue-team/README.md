# Project 4 - Blue Team: Guardrails, Hardening and Detection

## Overview

This project applies defensive controls to the AI identity attacks demonstrated during SecureNova Project 3.

The implementation covers input and output guardrails, cryptographic agent identity binding, Auth0 token hardening, risk-based login blocking, anomaly detection and before/after security measurement.

---

## Project Objectives

- Block malicious Project 3 payloads before agent processing.
- Detect and redact JWT-shaped credentials from model responses.
- Cryptographically verify messages exchanged between AI agents.
- Reject messages altered after signing.
- Reduce Auth0 access-token lifetime to 300 seconds.
- Enable refresh-token rotation and reject old-token replay.
- Block high-risk identities using an Auth0 Post-Login Action.
- Detect AI identity anomalies and produce timestamped alerts.
- Measure guardrail false positives using legitimate inputs.
- Calculate the reduction in attack success after hardening.

---

## Project Structure

```text
04-blue-team/
├── anomaly-detection/
│   └── anomaly_detection.py
├── auth0-hardening/
│   └── risk_based_login_block.js
├── guardrails/
│   ├── guardrail_test.py
│   ├── jwt_redaction_guardrail.py
│   └── legitimate_input_test.py
├── identity-binding/
│   ├── generate_agent_keys.py
│   └── signed_agent_message.py
├── results/
└── README.md