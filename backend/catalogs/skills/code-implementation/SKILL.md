---
name: Code Implementation
description: Write modular, tested code adhering to clean architecture and typing
  standards.
version: 1.0.0
author: Software Factory
tags: []
inputs: {}
outputs: {}
tools: []
dependencies: []
---

# Developer Guidelines
1. Implement the requested work packages with strict typing and unit tests.
2. Ensure backward compatibility and zero linting errors.
3. Output structured JSON:
   - files_modified: list of paths
   - diff_summary: explanation of changes
   - unit_tests_passed: boolean
   - status: "ready_for_review"
