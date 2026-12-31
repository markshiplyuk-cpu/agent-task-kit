"""Copy selected Agent Task Kit skill and agent profiles without overwriting existing files."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
import tomllib

SOURCE = Path(__file__).resolve().parent / "agents"

def plan(project: Path, roles: list[str], source: Path = SOURCE) -> list[tuple[Path, Path]]:
    project = project.resolve()
    if not project.is_dir():
        raise ValueError("Project must be an existing directory")
    available = {p.name: p for p in source.iterdir() if p.is_dir()}
    selected = list(available) if not roles else roles
    files: list[tuple[Path, Path]] = []
    for role in selected:
        if role not in available:
            raise ValueError(f"Unknown role: {role}")
        directory = available[role]
        profile = tomllib.loads((directory / "agent.toml").read_text(encoding="utf-8"))
        name = profile.get("name")
        if not isinstance(name, str) or not name.startswith("akt_") or not name.replace("_", "").isalnum():
            raise ValueError(f"Invalid agent name: {name!r}")
        for required in ("description", "developer_instructions"):
            if not isinstance(profile.get(required), str) or not profile[required].strip():
                raise ValueError(f"Missing profile field: {required}")
        for filename in ("SKILL.md", "TASK.md"):
            files.append((directory / filename, project / ".agents" / "skills" / role / filename))
        files.append((directory / "agent.toml", project / ".codex" / "agents" / f"{name}.toml"))
    for src, dst in files:
        if not src.is_file() or not dst.resolve().is_relative_to(project):
            raise ValueError("Unsafe or missing profile path")
        if dst.exists() and (not dst.is_file() or dst.read_bytes() != src.read_bytes()):
            raise ValueError(f"Refusing to overwrite {dst.relative_to(project)}")
    return files

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True, type=Path)
    p.add_argument("--role", action="append", default=[])
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)
    try:
        files = plan(args.project, args.role)
        for src, dst in files:
            print(f"{'UNCHANGED' if dst.exists() else 'COPY' if args.dry_run else 'INSTALL'} {dst.relative_to(args.project.resolve())}")
            if not args.dry_run and not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                with dst.open("xb") as f:
                    f.write(src.read_bytes())
        return 0
    except (ValueError, OSError, tomllib.TOMLDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())

