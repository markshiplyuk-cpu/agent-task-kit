# Install and configure Agent Task Kit in Codex

The four roles are separate **skills** (reusable workflow instructions) and optional named **custom agent profiles** (TOML instructions for delegated subagents). Use the coordinator as the primary session; delegate the worker and reviewer in order. The CLI implements an explicit gate, not autonomous spawning.

## Windows / PowerShell

From the repository folder, first preview the files that would be copied into an existing target project:
```powershell
python install_profiles.py --project 'C:\path\to\project' --dry-run
python install_profiles.py --project 'C:\path\to\project'
```

Install only the video role:
```powershell
python install_profiles.py --project 'C:\path\to\project' --role akt-video-editor --dry-run
python install_profiles.py --project 'C:\path\to\project' --role akt-video-editor
```

The script copies skills into .agents/skills/ and optional custom agents into .codex/agents/. It refuses to overwrite different files. It does not change config.toml, model, approval mode, credentials or existing agents. Choose the project directory yourself. Open a new local Codex chat in that project and explicitly invoke $akt-video-editor, $akt-software-engineer, $akt-project-coordinator or $akt-quality-reviewer.

For user-wide manual setup, copy the selected skill folder (SKILL.md and TASK.md) under ~/.agents/skills/ and rename/copy the standalone agent.toml to ~/.codex/agents/akt_video_editor.toml (or the matching name for another role). Project-level setup is recommended first. The exact profile and skill visibility depends on installed client version; verify discovery in a new session before delegating actual work.

## Start a real task

1. Copy the toolkit's example JSON contract to your project, adjust objectives, artifacts and checks. Keep private materials outside the public toolkit.
2. Run agent_task.py validate and status with your contract/workspace. Generate role-specific instructions for only the ready stage.
3. Open a local Codex chat and give it this first coordinator prompt:
```text
Use $akt-project-coordinator. Read my contract. Run the gate validator and status. Delegate the current ready stage to akt_video_editor or akt_software_engineer, as relevant. Wait. Ask akt_quality_reviewer to verify the actual artifacts independently. Record real review evidence. If any check fails, return specific defects to the worker and do not start a dependent stage. Use sequential handoffs; do not start agents merely to save time. Report uncertainties.
```

4. Use the role's TASK.md as an example and supply actual project requirements. The CLI does not launch agents. Codex does the delegation; the coordinator must run the CLI for every gate.
5. If task fails, inspect the agent thread and verified artifacts, not just status text; fix the specific failed stage.

## Optional concurrency configuration

If your Codex version supports custom agents, consult the existing .codex/config.toml before editing. A project can limit simultaneously open spawned threads with:
```toml
[agents]
max_concurrent_threads_per_session = 2
```

This excludes the primary session. Start with one execution agent and one independent reviewer, one at a time; large teams can consume more tokens. Model/reasoning is inherited by default. Change it in your own Codex controls if needed. Subagents inherit parent permissions; instructions cannot override managed policy or create a separate security sandbox. Never disable confirmations merely to simplify installation.

Official references:
- [Codex custom subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [OpenAI skill structure](https://developers.openai.com/plugins/build/skills)
- [Skill setup directories](https://developers.openai.com/api/reference/cli)
- [Testing Agent Skills](https://developers.openai.com/blog/eval-skills)

The profiles and installer are local release candidates; live invocation must be verified with the installed client before declaring integration complete.

