---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

Our Helm chart for the API service hard-codes the replica count, resource limits and the image tag
in `templates/deployment.yaml`. Move them into `values.yaml` with sensible defaults, add a
`values-production.yaml` override, and show how to template an optional HorizontalPodAutoscaler
that is only rendered when `autoscaling.enabled` is true.
