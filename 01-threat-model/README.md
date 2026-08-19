# Project 1 — Threat Model the AI Identity System

## Objective

This project performs threat modelling of SecureNova Inc.'s AI-powered
customer service platform. The platform uses Auth0 for identity management
and includes human users, AI agents, OAuth M2M clients, LLM services,
RAG components, MCP servers, and internal APIs.

## Identity Types Analysed

- Human User
- AI Agent
- OAuth Machine-to-Machine Client
- LLM API Key
- RAG Pipeline Service Identity
- MCP Server Identity

## Threat Modelling

A data-flow diagram was created to identify the major identity flows and
trust boundaries between:

- User Layer
- AI Agent Layer
- External AI/RAG Services
- Internal API Layer

STRIDE threat modelling was applied to the identity flows.

The following STRIDE categories were evaluated:

- Spoofing
- Tampering
- Repudiation
- Information Disclosure
- Denial of Service
- Elevation of Privilege

## Attack Trees

Three attack trees were developed:

### 1. LLM API Key Exfiltration

Goal: Exfiltrate an LLM API key through attacks such as prompt injection,
system prompt extraction, and malicious RAG content.

### 2. Agent Identity Spoofing

Goal: Gain elevated API scope by impersonating or spoofing a trusted
AI agent identity.

### 3. RAG Chunk Poisoning

Goal: Manipulate AI agent behaviour by inserting malicious instructions
into knowledge retrieved through the RAG pipeline.

## Risk Assessment

Threats were scored using:

Risk Score = Likelihood × Impact

Likelihood and impact were rated from 1 to 5.

The resulting threats were ranked according to their calculated risk
scores and assigned to appropriate security owners.

## MITRE ATLAS Mapping

Attack paths were mapped to relevant MITRE ATLAS techniques.

RAG Chunk Poisoning was mapped to:

**AML.T0070 — RAG Poisoning**

## Project 1 Deliverables

- AI Identity Data-Flow Diagram
- Trust Boundary Analysis
- STRIDE Threat Matrix
- Three Attack Trees
- Risk Assessment
- Risk-Ranked Threat Register
- MITRE ATLAS Mapping

## Status

Project 1 completed.
