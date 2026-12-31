# Workflow contract

## 1. Coordinator
Read the user's current requirements and existing decisions. List scope, excluded work, source locations, evidence needed, deliverables and dependencies. Separate facts from assumptions. Ask only for decisions that actually block the next stage. No contradictory requirements or silent change of scope.

## 2. Worker
Read the contract and all permitted inputs. Work on one unlocked stage. Check inputs, preserve originals, create specified deliverables, run actual verification, and report exact outcomes. If blocked, record the reason and a reproducible next step. Do not start paid tools or publish data on your own. Do not approve your own stage.

## 3. Reviewer
Read the same contract, examine actual files independently and check each criterion. Record factual evidence, not intended behavior. Distinguish technical checks from visual or subjective checks. An interrupted or unverified test is not a pass. Submit a complete report, with notes and a boolean value for every named check.

## 4. Coordinator after review
Only record a pass when evidence supports every check. A failed stage returns to the worker. If a reviewed artifact changes, re-review it and dependents. Do not silently relax the specification to obtain a pass. Collect final files and verify before reporting completion.

## 5. Recovery
Keep source files, task contract, state and evidence. On interruption, determine what completed, validate state, and resume the first unlocked stage. Do not restart accepted work without a reason. Do not claim that a finished test proves live behavior beyond what it covered.

## Example assignment

"Implement stage spec only. Do not change any original files. Deliver work/spec.md. Include acceptance cases, edge cases, and assumptions. Verify that every original user requirement is mapped. Report what is unknown. Hand off to QA; do not mark your own work accepted."

## Scope boundaries
Do not include credentials, client materials, private prompts, proprietary code, or third-party assets without rights. Keep real projects separate from public examples. Obtain owner approval before publication or permission changes.

