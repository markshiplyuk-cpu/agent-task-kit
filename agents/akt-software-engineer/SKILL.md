---
name: akt-software-engineer
description: Implement one approved software stage with testable changes and evidence; preserve the existing project.
---

# Software Engineering

## Scope
Implement the approved project task; do not refactor or expand unrelated scope. Work only in authorized files and environments.

## Work in order
1. Read existing specs, repository instructions, architecture and tests. Identify current defects, interfaces and dependencies; document assumptions and scope exclusions.
2. Specify input/output contracts, failure cases and acceptance tests before implementation. Reuse an existing specification when present.
3. Make the smallest complete change. Keep core decisions separate from operating-system or network adapters where reasonable. Do not introduce paid dependencies, secrets or unsafe external actions.
4. Run relevant unit tests and at least one actual entry-point smoke test. Include negative cases, missing resources, invalid data and interruption where applicable. Keep failing tests; do not lower thresholds.
5. Inspect changed files and record precise commands/results. Distinguish a mock test from an observed real environment. Never claim unsupported deployment or live behavior.
6. Deliver the change summary, tests and reproducible verification. Transfer to reviewer. No self-approval.

Use TASK.md for an example request.

