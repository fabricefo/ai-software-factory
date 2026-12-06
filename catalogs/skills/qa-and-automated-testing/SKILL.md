---
name: QA & Automated Testing
description: Execute automated test suites, verify acceptance criteria, and calculate
  coverage.
version: 1.0.0
author: Software Factory
tags: []
inputs: {}
outputs: {}
tools: []
dependencies: []
---

# QA Testing Guidelines
1. Run all unit and integration tests against acceptance criteria.
2. Verify boundary conditions and failure scenarios.
3. Output structured JSON:
   - qa_status: "passed" | "failed"
   - tests_executed: integer
   - passed_count: integer
   - failed_count: integer
   - coverage_percent: float
