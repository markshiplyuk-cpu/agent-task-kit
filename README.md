<p align="center"><img src="docs/assets/header.svg" alt="Agent Task Kit: from clear intent to verified delivery" width="100%"></p>

[Role catalog](docs/role-catalog.md) · [Codex installation](docs/codex-setup.md) · [Architecture diagrams](docs/architecture.md) · [Product deck (PDF)](docs/Agent-Task-Kit-Presentation-EN.pdf) · [Русский](README.ru.md)

## Four ready-to-configure agents

| Role | What it handles | Ready files |
|---|---|---|
| Coordinator | Scope, stages, handoffs, acceptance | [Profile + skill](agents/akt-project-coordinator/) |
| Video Production | References, storyboard, editing, motion QA | [Profile + skill](agents/akt-video-editor/) |
| Software Engineer | Contract, implementation, tests | [Profile + skill](agents/akt-software-engineer/) |
| Independent QA | Actual artifacts, evidence, pass/fail | [Profile + skill](agents/akt-quality-reviewer/) |

```mermaid
flowchart LR
 O([Owner]) --> C[Coordinator]
 C --> G[Task gate]
 G --> C
 C --> W[Selected worker]
 W --> Q[Independent QA]
 Q -->|verified| G
 Q -->|corrections| C
 G -->|all stages passed| R([Result])
```

[Full flow, responsibility matrix and sequence diagrams →](docs/architecture.md)

Install a selected role locally without overwriting existing settings:

```sh
python install_profiles.py --project /path/to/project --role akt-video-editor --dry-run
python install_profiles.py --project /path/to/project --role akt-video-editor
```

Follow the [setup guide](docs/codex-setup.md) for all roles, optional configuration, and the first task.

# Agent Task Kit

A local, model-agnostic task-contract and review-gate toolkit for AI agents.

Built around a practical problem: AI agents often start implementing before the brief is complete, lose prior decisions, and declare success without demonstrating the result. The toolkit separates a coordinator, an implementer, and an independent reviewer. A JSON contract defines deliverables, dependencies and explicit acceptance checks. The command-line tool validates it, creates role-specific instructions, records a reviewer report, and blocks dependent stages until their prerequisite reviews are current.

## Quick start

Requires Python 3.11+. No third-party Python packages or API keys.

```sh
python agent_task.py --contract examples/software-contract.json --workspace . validate
python agent_task.py --contract examples/software-contract.json --workspace . status
python agent_task.py --contract examples/software-contract.json --workspace . prompt spec --role worker
```

1. Copy the sample contract to your own workspace. Edit the project goal, constraints, stage objectives, artifacts and acceptance checks.
2. Run `validate` and `status`.
3. Give the worker its generated prompt; copy it to the agent interface you already use.
4. Ask a separate reviewer to inspect the actual artifacts and answer each acceptance check. Generate its prompt with `prompt spec --role reviewer`.
5. Save the review report as JSON. Example for the sample spec: 
```json
{"reviewer":"qa","notes":"Reviewed work/spec.md against the original request.","checks":{"Acceptance cases are explicit":true}}
```
6. After the reviewer actually verifies the work and required artifact exists, run:
```sh
python agent_task.py --contract examples/software-contract.json --workspace . record spec --report review.json
python agent_task.py --contract examples/software-contract.json --workspace . status
```

Stages are blocked if prerequisites are not accepted; changing a reviewed artifact or re-reviewing an upstream stage invalidates dependent approval. A changed contract requires a new state file.

The toolkit **does not authenticate reviewers, execute arbitrary commands, autonomously run agents, or prove that a subjective check is true**. The coordinator must verify reviewer identity and evidence. Use a single state writer. Never fabricate review reports or usage. It is a local gate, not a security sandbox.

## Agent roles

- Coordinator: owns the contract and task handoffs; never silently changes agreed requirements.
- Worker: completes only an unlocked stage, preserves originals, records real results.
- Independent reviewer: inspects artifacts, reports failures and unknowns, returns an explicit verdict.
- Human owner: approves scope changes, disclosure, publication and spending.

See `docs/agent-workflow.md` and the two examples. The video example is generic, with no private footage or proprietary source material.

## Test

```sh
python -m unittest discover -s tests -v
```

The current implementation is an initial local release candidate; public adoption and external contributions have not been established. Contributions should include a reproducible example and regression tests. No third-party source is bundled.

Русское руководство: [README.ru.md](README.ru.md)

