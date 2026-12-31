"""Local, dependency-free task contracts and approval gates."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

class ContractError(ValueError):
    pass

def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise ContractError(f"Cannot read {path.name}: {exc}") from exc
    if not isinstance(value, dict):
        raise ContractError(f"{path.name} must contain a JSON object")
    return value

def valid_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())

def text_list(value: Any, label: str, *, empty: bool = False) -> list:
    if not isinstance(value, list) or not all(valid_text(x) for x in value) or (not value and not empty):
        raise ContractError(f"{label} must be a {'possibly empty' if empty else 'nonempty'} list of strings")
    if len(set(value)) != len(value):
        raise ContractError(f"{label} contains duplicates")
    return value

def safe_file(root: Path, name: str) -> Path:
    if not valid_text(name) or "\\" in name or ":" in name or name.startswith("/") or ".." in name.split("/"):
        raise ContractError(f"Unsafe artifact path: {name!r}")
    candidate = (root / name).resolve()
    if not candidate.is_relative_to(root.resolve()) or candidate == root.resolve():
        raise ContractError(f"Artifact leaves workspace: {name!r}")
    return candidate

def validate(data: dict, root: Path) -> dict:
    for key in ("project", "goal", "worker", "reviewer"):
        if not valid_text(data.get(key)):
            raise ContractError(f"Missing field: {key}")
    if data["worker"].strip().casefold() == data["reviewer"].strip().casefold():
        raise ContractError("Worker and reviewer must be different roles")
    text_list(data.get("constraints"), "constraints")
    stages = data.get("stages")
    if not isinstance(stages, list) or not stages:
        raise ContractError("stages must be a nonempty list")
    seen: set[str] = set()
    artifacts: set[Path] = set()
    for stage in stages:
        if not isinstance(stage, dict):
            raise ContractError("Every stage must be an object")
        sid = stage.get("id")
        if not isinstance(sid, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", sid) or sid in seen:
            raise ContractError(f"Invalid or duplicate stage id: {sid!r}")
        if not valid_text(stage.get("objective")):
            raise ContractError(f"{sid}: missing objective")
        deps = text_list(stage.get("depends_on"), f"{sid}.depends_on", empty=True)
        if any(dep not in seen for dep in deps):
            raise ContractError(f"{sid}: dependencies must be earlier stages")
        for artifact in text_list(stage.get("artifacts"), f"{sid}.artifacts"):
            file = safe_file(root, artifact)
            if file in artifacts:
                raise ContractError(f"{sid}: artifact already belongs to a stage: {artifact}")
            artifacts.add(file)
        text_list(stage.get("checks"), f"{sid}.checks")
        seen.add(sid)
    return data

def contract_hash(data: dict) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()

def empty_state(data: dict) -> dict:
    return {"contract_sha256": contract_hash(data), "reviews": {}}

def load_state(path: Path, data: dict) -> dict:
    if not path.exists():
        return empty_state(data)
    state = read_json(path)
    if state.get("contract_sha256") != contract_hash(data):
        raise ContractError("Contract changed. Use a new state file; previous reviews cannot authorize this revision.")
    if not isinstance(state.get("reviews"), dict):
        raise ContractError("Invalid review state")
    return state

def stage_map(data: dict) -> dict:
    return {stage["id"]: stage for stage in data["stages"]}

def review_is_current(root: Path, stage: dict, record: Any, reviewer: str) -> bool:
    if not isinstance(record, dict) or record.get("reviewer") != reviewer or record.get("verdict") != "pass":
        return False
    if not valid_text(record.get("notes")) or record.get("checks") != {check: True for check in stage["checks"]}:
        return False
    expected = record.get("artifacts")
    if not isinstance(expected, dict) or set(expected) != set(stage["artifacts"]):
        return False
    try:
        return all(safe_file(root, name).is_file() and digest(safe_file(root, name)) == sha
                   for name, sha in expected.items())
    except (OSError, ContractError):
        return False

def statuses(data: dict, root: Path, state: dict) -> dict[str, str]:
    result: dict[str, str] = {}
    reviews = state["reviews"]
    for stage in data["stages"]:
        sid = stage["id"]
        record = reviews.get(sid)
        if any(result.get(dep) != "accepted" for dep in stage["depends_on"]):
            result[sid] = "blocked"
        elif not record:
            result[sid] = "ready"
        elif review_is_current(root, stage, record, data["reviewer"]):
            result[sid] = "accepted"
        else:
            result[sid] = "needs_rework_or_review"
    return result

def make_prompt(data: dict, root: Path, state: dict, stage_id: str, role: str) -> str:
    stage = stage_map(data).get(stage_id)
    if stage is None:
        raise ContractError(f"Unknown stage: {stage_id}")
    status = statuses(data, root, state)[stage_id]
    if status == "blocked":
        raise ContractError(f"{stage_id} is blocked by unaccepted dependencies")
    if role not in ("worker", "reviewer"):
        raise ContractError("Unknown role")
    lines = [f"# {data['project']} — {stage_id}", f"Role: {data[role]}", "",
             f"Project goal: {data['goal']}", f"Stage objective: {stage['objective']}",
             "Constraints:", *[f"- {x}" for x in data["constraints"]],
             "Deliverables:", *[f"- {x}" for x in stage["artifacts"]],
             "Acceptance checks:", *[f"- {x}" for x in stage["checks"]], ""]
    if role == "worker":
        lines += ["Complete only this stage. Preserve originals. Do not weaken the contract.",
                  "Verify actual outputs; report missing evidence and blockers honestly.",
                  "Do not self-approve. Hand artifacts and evidence to the reviewer."]
    else:
        lines += ["Independently inspect every named artifact and run the acceptance checks.",
                  "For each check, return true only if verified. Record exact findings in notes.",
                  "If any check fails or cannot be verified, return false; never pretend acceptance.",
                  'Return JSON: {"reviewer": "' + data["reviewer"] + '", "notes": "...", "checks": {...}}.',
                  "The coordinator records this review. A failed gate requires correction."]
    return "\n".join(lines)

def record_review(data: dict, root: Path, state: dict, stage_id: str, report: dict) -> dict:
    stage = stage_map(data).get(stage_id)
    if stage is None:
        raise ContractError(f"Unknown stage: {stage_id}")
    if statuses(data, root, state)[stage_id] == "blocked":
        raise ContractError(f"{stage_id}: prerequisites are not accepted")
    if report.get("reviewer") != data["reviewer"]:
        raise ContractError("Report must name the configured independent reviewer")
    notes, checks = report.get("notes"), report.get("checks")
    if not valid_text(notes) or not isinstance(checks, dict) or set(checks) != set(stage["checks"]) or any(type(x) is not bool for x in checks.values()):
        raise ContractError("Report requires notes and one true/false value for every acceptance check")
    hashes: dict[str, str] = {}
    for artifact in stage["artifacts"]:
        file = safe_file(root, artifact)
        if file.is_file():
            hashes[artifact] = digest(file)
        elif all(checks.values()):
            raise ContractError(f"Cannot pass: missing artifact {artifact}")
    state["reviews"][stage_id] = {"reviewer": data["reviewer"], "notes": notes, "checks": checks,
                                   "verdict": "pass" if all(checks.values()) else "fail", "artifacts": hashes}
    # Re-review of a stage invalidates downstream approvals, even when output hashes did not change.
    affected = {stage_id}
    for dependent in data["stages"]:
        if dependent["id"] != stage_id and any(dep in affected for dep in dependent["depends_on"]):
            affected.add(dependent["id"])
            state["reviews"].pop(dependent["id"], None)
    return state

def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.write("\n")
    try:
        temp.replace(path)
    finally:
        if temp.exists():
            temp.unlink()

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--state", default=".agent-task-state.json")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    sub.add_parser("status")
    prompt = sub.add_parser("prompt")
    prompt.add_argument("stage")
    prompt.add_argument("--role", choices=["worker", "reviewer"], required=True)
    review = sub.add_parser("record")
    review.add_argument("stage")
    review.add_argument("--report", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        root = args.workspace.resolve()
        if not root.is_dir():
            raise ContractError("Workspace must be an existing directory")
        data = validate(read_json(args.contract), root)
        if args.command == "validate":
            print(f"VALID: {len(data['stages'])} stages")
            return 0
        state_path = safe_file(root, args.state)
        if state_path == args.contract.resolve() or any(state_path == safe_file(root, a) for s in data["stages"] for a in s["artifacts"]):
            raise ContractError("State must not overwrite the contract or a deliverable")
        state = load_state(state_path, data)
        if args.command == "status":
            print(json.dumps(statuses(data, root, state), indent=2))
        elif args.command == "prompt":
            print(make_prompt(data, root, state, args.stage, args.role))
        elif args.command == "record":
            if state_path == args.report.resolve():
                raise ContractError("State must not overwrite review report")
            save_state(state_path, record_review(data, root, state, args.stage, read_json(args.report)))
            print(statuses(data, root, state)[args.stage])
        return 0
    except (ContractError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())

