---
name: Technical Planning
description: Decompose architectural designs into concrete, bite-sized executable
  work packages.
version: 1.0.0
author: Software Factory
tags: []
inputs: {}
outputs: {}
tools: []
dependencies: []
---

# Technical Planning Guidelines
1. Break down architecture and specifications into sequential tasks (Work Packages).
2. Define dependencies between tasks.
3. Output structured JSON:
   - work_packages: list of {task_id, name, files_to_touch}
   - estimated_effort
   - status: "ready_for_development"
