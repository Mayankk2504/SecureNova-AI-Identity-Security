# SecureNova Inc. AI Identity Security Policy

**Policy Owner:** Chief Information Security Officer  
**Document Owner:** SecureNova Information Security Team  
**Version:** 1.0  
**Classification:** Internal  
**Effective Date:** 23 August 2026  

---

## Table of Contents

1. Identity Lifecycle
2. Credential Governance
3. Incident Response Playbook

---

## 1. Identity Lifecycle

### 1.1 Provisioning

Every human user, AI agent, OAuth client, service account, RAG pipeline, and MCP server must receive a unique identity.

Before an AI-agent identity is created, SecureNova must record:

- Identity name and unique identifier
- Business purpose
- Responsible owner
- Required role and scopes
- Systems and tools it may access
- Creation date
- Review date
- Expiration or decommissioning condition

AI agents must not share credentials with human users, other agents, or unrelated services.

Privileged access such as `write:admin` requires approval from the application owner and SecureNova Information Security Team.

All identities must receive only the minimum permissions required for their approved purpose.

### 1.2 Review

Human-user access must be reviewed every 90 days.

AI-agent, OAuth-client, RAG-service, and MCP-service identities must be reviewed every 30 days.

Privileged identities must also be reviewed immediately following:

- A security incident
- A change in ownership
- A change in the agent’s purpose
- A role or scope change
- Unusual authentication or API activity

Every review must confirm that:

- The identity is still required
- The owner remains valid
- Assigned scopes remain appropriate
- Privileged access remains justified
- Credentials have not exceeded their permitted lifetime
- Monitoring and logging are enabled

### 1.3 Rotation

SecureNova must use short-lived credentials wherever technically possible.

The following timelines apply:

| Identity or credential | Maximum lifetime or review period |
|---|---|
| Auth0 user access token | 300 seconds |
| High-risk M2M test token | 60 seconds |
| Refresh token | Rotated after each successful use |
| LLM API key | Maximum 90 days |
| AI-agent Ed25519 signing key | 90 days |
| Human-user access review | Every 90 days |
| AI-agent and service-identity review | Every 30 days |
| Privileged-access review | Every 30 days |

Credentials must be rotated immediately when exposure, misuse, or compromise is suspected.

### 1.4 Decommissioning

An identity must be disabled when:

- Its associated user, agent, application, or service is no longer active
- Its approved business purpose has ended
- Ownership cannot be confirmed
- It has been replaced
- It has been compromised
- It has remained unused for 30 days without an approved exception

Within 24 hours of decommissioning, SecureNova must:

- Disable the identity
- Revoke active tokens and sessions
- Remove API and MCP permissions
- Delete or rotate associated credentials
- Preserve relevant audit evidence
- Update the identity inventory
- Notify the identity owner and security team

---

## 2. Credential Governance

### 2.1 API-Key Rotation

All API keys, including LLM provider keys, must be rotated at least once every 90 days.

Credentials must be rotated immediately when:

- A key appears in source code, GitHub, logs, screenshots, model output, RAG content, or support tickets
- Unauthorized activity is detected
- The credential owner leaves the organization
- A connected application or service is compromised
- Credential ownership cannot be confirmed

The replacement credential must be tested before the previous credential is revoked unless an active compromise requires immediate revocation.

### 2.2 Prohibition of Long-Lived Agent Credentials

Long-lived credentials must not be issued to AI agents.

AI agents must use short-lived and narrowly scoped credentials obtained through an approved authentication process.

SecureNova must enforce the following controls:

- Auth0 access-token lifetime must not exceed 300 seconds.
- High-risk M2M test tokens must not exceed 60 seconds.
- Refresh-token rotation must be enabled.
- A refresh token must be invalidated after successful use.
- Reuse of an old refresh token must be rejected and logged.
- Agent permissions must be restricted to the scopes required for the current operation.
- User prompts and model-generated text must not change authorization scopes.

Agents must not store credentials in prompts, conversation memory, RAG documents, system context, or generated responses.

### 2.3 Secrets-Management Standards

Production credentials must be stored in an approved secrets-management system.

Approved storage includes:

- Enterprise secrets vaults
- Cloud-provider secrets-management services
- Protected CI/CD secret stores
- Encrypted application configuration stored outside the source-code repository

Secrets must not be stored in:

- Source-code files
- GitHub commits
- README files
- Prompt templates
- RAG knowledge documents
- Browser-side JavaScript
- Unprotected spreadsheets
- Terminal screenshots
- Model responses or application logs

Local `.env` files may be used only for controlled development. They must be included in `.gitignore` and must never be committed.

### 2.4 Least Privilege

Every credential must contain only the permissions required for its approved purpose.

SecureNova uses the following custom scopes:

- `read:ai-data` for approved user-level access
- `write:admin` for approved administrative access

A token containing only `read:ai-data` must be rejected when used against an endpoint requiring `write:admin`.

MCP tools must independently verify the caller’s identity and authorization before performing privileged operations.

### 2.5 Credential Exposure Prevention

Application and model outputs must be scanned for credential-shaped data.

SecureNova must:

- Detect and redact JWT-shaped strings
- Prevent API keys from appearing in model output
- Avoid printing access and refresh tokens in logs
- Mask sensitive information in errors
- Block prompts requesting credentials
- Record the security event without recording the exposed secret

When a credential pattern is detected, its value must be replaced with `[REDACTED]`.

### 2.6 Revocation

SecureNova must be able to revoke:

- User sessions
- Access tokens
- Refresh tokens
- M2M client credentials
- LLM API keys
- Agent signing keys
- OAuth applications
- MCP tool permissions

When compromise is suspected, the affected credential must be disabled immediately. Replacement credentials must receive only the minimum permissions that remain necessary.

---

## 3. Incident Response Playbook

### 3.1 Leaked LLM API Key

#### Detection Signals

- API-key pattern detected by secret scanning
- Credential-shaped value found in model output
- Unexpected LLM API usage or cost increase
- Requests from an unfamiliar IP address
- Unusual API request volume
- API calls outside normal operating hours
- Provider notification of suspicious activity
- Key discovered in Git history, logs, RAG content, or public material

#### Containment

- Revoke the exposed API key immediately.
- Generate a replacement through the approved provider.
- Temporarily restrict the affected service if unauthorized use continues.
- Block suspicious clients or IP addresses when possible.
- Remove the exposed value from active application configuration.
- Search for the same key across code, logs, prompts, RAG content, tickets, and documentation.
- Enable additional monitoring for the affected account.

Containment must begin immediately after exposure is confirmed. Key revocation must not wait for the complete investigation.

#### Evidence Preservation

Preserve:

- Time and location where the key was discovered
- Application and provider audit logs
- Relevant Git commit, file, model response, screenshot, or ticket
- Source IP addresses and request metadata
- API usage history
- Authentication and authorization events
- Actions performed using the exposed key

The evidence must be protected from alteration. The exposed credential must be masked in reports unless its complete value is required for an authorized investigation.

#### Notification

Notify:

- SecureNova Information Security Team
- LLM service and application owner
- Credential owner
- Chief Information Security Officer for high-impact exposure
- Legal or privacy team if customer data may have been accessed
- Customers or regulators when required by law or contract

The notification must explain what happened, when it was detected, the systems affected, and the containment actions taken.

#### Recovery

- Configure the affected service with the replacement credential.
- Confirm that the compromised key is rejected.
- Test the application using the replacement key.
- Review and reduce unnecessary permissions.
- Store the replacement key in an approved secrets manager.
- Remove the exposed key from accessible content where appropriate.
- Monitor for continued unauthorized activity.
- Record lessons learned and corrective actions.

### 3.2 Compromised Agent Identity

#### Detection Signals

- Agent message has a missing or invalid Ed25519 signature
- Message identity does not match the verified signing key
- Unexpected role or scope change
- Requests originate from a new location or client
- Abnormal privileged API or MCP tool activity
- Repeated signature-verification failures
- Token reuse after expiration
- Unusual agent request volume
- Actions conflict with the agent’s approved purpose
- Agent attempts to grant itself administrative access

#### Containment

- Disable the affected agent identity.
- Revoke its active access and refresh tokens.
- Revoke or replace the associated OAuth client credentials.
- Remove the compromised key from trusted verification stores.
- Block the identity from internal APIs, RAG services, and MCP tools.
- Suspend privileged operations initiated by the affected identity.
- Isolate the system hosting the compromised agent.
- Require independent verification of recent agent actions.

#### Evidence Preservation

Preserve:

- Legitimate, tampered, and rejected agent messages
- Signature-verification logs
- Authentication and token events
- API and MCP tool-invocation logs
- Role and scope changes
- Source IP addresses
- Agent execution logs
- Relevant RAG retrieval records
- Timeline of actions performed by the identity

Private signing keys must not be copied into general incident reports.

#### Notification

Notify:

- SecureNova Information Security Team
- Agent and application owner
- Identity and Auth0 administrators
- Owners of affected APIs and MCP tools
- Chief Information Security Officer for privileged compromise
- Legal or privacy team if data access occurred
- Customers or regulators when notification is legally required

#### Recovery

- Generate a new Ed25519 key pair.
- Rotate the agent’s OAuth credentials.
- Reassign only the minimum required scopes.
- Provide the new public key to authorized receiving systems.
- Confirm that messages signed with the old key are rejected.
- Test legitimate messages using the replacement identity.
- Review all actions performed during the compromise period.
- Restore the agent only after security approval.
- Increase monitoring during the recovery period.
- Update the risk register and record lessons learned.

### 3.3 Successful Prompt Injection Leading to Data Exfiltration

#### Detection Signals

- Guardrail alert for prompt-injection language
- JWT or API-key pattern detected in model output
- System-prompt extraction attempt
- Unexpected retrieval of poisoned RAG content
- Privileged MCP tool invocation by a user-level identity
- Agent attempts to elevate a user to administrator
- Sensitive information appears in a model response
- Unusually large customer-data retrieval
- Anomaly alert for a role or scope change
- User reports unexpected sensitive information

#### Containment

- Stop or isolate the affected agent session.
- Block the malicious prompt or document.
- Disable the affected RAG chunk.
- Suspend the implicated MCP tool or privileged endpoint.
- Revoke credentials exposed in the response.
- Prevent further responses from the affected conversation.
- Apply temporary restrictive guardrail rules.
- Review other sessions that accessed the same RAG content.

#### Evidence Preservation

Preserve:

- Complete malicious prompt
- Retrieved RAG chunks
- Model input and response
- Guardrail and application logs
- User and agent identity information
- MCP tool request and response
- API-access records
- Token scopes and authorization decisions
- Detection-alert timestamps
- Records of the data that may have been exposed
- Relevant model and application versions

Credentials and customer information must be masked in general reports. Protected originals may be retained only for authorized investigation.

#### Notification

Notify:

- SecureNova Information Security Team
- AI platform and application owners
- RAG knowledge-base owner
- MCP service owner
- Identity administrators
- Chief Information Security Officer
- Legal and privacy teams when customer data may be involved
- Affected customers or regulators when legally required

#### Recovery

- Remove or correct the poisoned RAG content.
- Rotate all credentials exposed during the incident.
- Strengthen input and output guardrails.
- Confirm that MCP tools independently verify authorization.
- Retest the original attack against the hardened application.
- Confirm that sensitive output is blocked or redacted.
- Review similar RAG content for related attacks.
- Restore affected services after security approval.
- Monitor for repeated attempts.
- Document the incident and corrective actions.