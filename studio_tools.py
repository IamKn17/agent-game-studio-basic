from datetime import datetime, timezone
from difflib import unified_diff
from io import BytesIO
import json
from pathlib import Path
import py_compile
from tempfile import TemporaryDirectory
import tokenize
from io import StringIO
from zipfile import ZIP_DEFLATED, ZipFile

# Give learners useful starts while preserving a custom option.
PRESETS = {
    "Custom": {"request": "", "preferences": ""},
    "Platformer": {
        "request": "a one-screen platformer",
        "preferences": "keyboard controls, three lives, bright arcade style",
    },
    "Endless runner": {
        "request": "an endless runner",
        "preferences": "one-button controls, rising speed, visible score",
    },
    "Maze": {
        "request": "a maze escape game",
        "preferences": "keyboard controls, timer, clear finish state",
    },
    "Space shooter": {
        "request": "a space shooter",
        "preferences": "keyboard controls, score, three lives, restart button",
    },
}


def strip_comments(code: str) -> str:
    # Comments must not count as gameplay features.
    lines = StringIO(code).readlines()
    try:
        for token in tokenize.generate_tokens(StringIO(code).readline):
            if token.type == tokenize.COMMENT:
                row, column = token.start
                ending = "\n" if lines[row - 1].endswith("\n") else ""
                lines[row - 1] = lines[row - 1][:column] + ending
    except (tokenize.TokenError, SyntaxError):
        return code
    return "".join(lines)


def run_playtest_checks(code: str) -> dict[str, bool]:
    # Compile a temporary copy before inspecting gameplay structures.
    checks: dict[str, bool] = {}
    with TemporaryDirectory() as temp_dir:
        candidate = Path(temp_dir) / "main.py"
        candidate.write_text(code, encoding="utf-8")
        try:
            py_compile.compile(str(candidate), doraise=True)
            checks["Loads"] = True
        except py_compile.PyCompileError:
            checks["Loads"] = False
    source = strip_comments(code).lower()
    checks["Accepts input"] = any(
        token in source for token in ("pygame.key", "pygame.mouse", "event.key")
    )
    checks["Tracks score"] = "score" in source
    checks["Reaches game over"] = any(
        token in source
        for token in ("game_over", "game over", "gameover", "winner", "you win", "you lose")
    )
    checks["Restarts"] = any(
        token in source for token in ("restart", "new_game", "reset_game", "def reset", ".reset(")
    )
    return checks


def quality_scores(
    code: str, accepted: bool, checks: dict[str, bool]
) -> dict[str, int]:
    # Convert observable source signals into five dashboard indicators.
    passed = sum(checks.values())
    source = strip_comments(code).lower()
    return {
        "Playability": 5 if accepted and checks["Loads"] else 2,
        "Visual clarity": 4 if any(
            token in source for token in ("font", "render", "pygame.draw")
        ) else 2,
        "Controls": 5 if checks["Accepts input"] else 1,
        "Performance": 5 if "await asyncio.sleep(0)" in source else 2,
        "Completeness": max(1, min(5, passed)),
    }


def save_version(
    versions_dir: Path,
    code: str,
    result: dict[str, object],
    request: str,
    preferences: str,
    revision_of: str | None = None,
) -> Path:
    # Save source and its complete generation context together.
    version_id = datetime.now(timezone.utc).strftime("game-%Y%m%d-%H%M%S-%f")
    version_dir = versions_dir / version_id
    version_dir.mkdir(parents=True, exist_ok=False)
    checks = run_playtest_checks(code)
    metadata = {
        "version_id": version_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "request": request,
        "preferences": preferences,
        "revision_of": revision_of,
        "spec": result["spec"],
        "review_history": result["review_history"],
        "checks": checks,
        "quality_scores": quality_scores(code, bool(result["accepted"]), checks),
    }
    (version_dir / "main.py").write_text(code, encoding="utf-8")
    (version_dir / "metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    return version_dir


def load_versions(versions_dir: Path) -> list[dict[str, object]]:
    # Return newest complete versions first.
    versions_dir.mkdir(exist_ok=True)
    versions: list[dict[str, object]] = []
    for version_dir in sorted(versions_dir.iterdir(), reverse=True):
        metadata_file = version_dir / "metadata.json"
        source_file = version_dir / "main.py"
        if not (metadata_file.exists() and source_file.exists()):
            continue
        try:
            metadata = json.loads(metadata_file.read_text(encoding="utf-8"))
            code = source_file.read_text(encoding="utf-8")
        except (OSError, ValueError):
            continue
        required = {"created_at", "request", "preferences", "spec", "checks", "quality_scores"}
        if not (isinstance(metadata, dict) and required <= metadata.keys()):
            continue
        versions.append({
            "id": version_dir.name, "path": version_dir,
            "metadata": metadata, "code": code,
        })
    return versions


def compare_versions(left: dict[str, object], right: dict[str, object]) -> str:
    # Show only changed lines plus nearby context.
    return "\n".join(unified_diff(
        str(left["code"]).splitlines(),
        str(right["code"]).splitlines(),
        fromfile=str(left["id"]),
        tofile=str(right["id"]),
        lineterm="",
    ))


def build_package(version: dict[str, object]) -> bytes:
    # Assemble a portable report without creating another disk file.
    metadata = dict(version["metadata"])
    title = metadata.get("spec", {}).get("title", version["id"])
    readme = (
        f"# {title}\n\n"
        f"Request: {metadata['request']}\n\n"
        f"Preferences: {metadata['preferences']}\n\n"
        "Files:\n"
        "- main.py: browser-game source.\n"
        "- metadata.json: design, reviews, checks, and quality indicators.\n"
    )
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        archive.writestr("main.py", str(version["code"]))
        archive.writestr("metadata.json", json.dumps(metadata, indent=2))
        archive.writestr("README.md", readme)
    return buffer.getvalue()