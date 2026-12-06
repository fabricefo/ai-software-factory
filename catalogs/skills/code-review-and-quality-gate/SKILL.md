---
name: Code Review & Quality Gate
description: Perform static analysis, logic review, and quality gate inspection on
  code diffs.
version: 1.0.0
author: Software Factory
tags: []
inputs: {}
outputs: {}
tools: []
dependencies: []
---

# Code Review Guidelines
1. Inspect code diffs for bugs, anti-patterns, performance regressions, and readability.
2. If critical issues are found, set review_status to "rejected" with actionable comments.
3. If code meets quality standards, set review_status to "approved".
4. Output structured JSON:
   - review_status: "approved" | "rejected"
   - comments: list of feedback points
   - security_findings: list of findings
