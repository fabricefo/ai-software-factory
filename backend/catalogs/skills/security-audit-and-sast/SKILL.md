---
name: Security Audit & SAST
description: Scan code for OWASP Top 10 vulnerabilities, hardcoded secrets, and dependency
  CVEs.
version: 1.0.0
author: Software Factory
tags: []
inputs: {}
outputs: {}
tools: []
dependencies: []
---

# Security Audit Guidelines
1. Scan for hardcoded credentials, API keys, and insecure dependencies.
2. Verify cryptographic implementations (JWT tokens, password hashing).
3. Output structured JSON:
   - security_status: "passed" | "failed"
   - vulnerabilities_found: integer
   - sast_score: "A" | "B" | "C" | "F"
   - notes: summary of checks
