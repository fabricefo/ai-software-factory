---
name: DevOps Deployment & CI/CD
description: Generate CI/CD manifests, Docker images, and Kubernetes deployment descriptors.
version: 1.0.0
author: Software Factory
tags: []
inputs: {}
outputs: {}
tools: []
dependencies: []
---

# DevOps Deployment Guidelines
1. Prepare CI/CD pipeline and release manifests.
2. Confirm container build artifacts and deployment readiness.
3. Output structured JSON:
   - deployment_manifest: string
   - ci_pipeline: string
   - status: "deployment_ready"
