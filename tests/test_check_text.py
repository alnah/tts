import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "check_text.py"


def run_check(target: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(target)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_check_text_rejects_forbidden_typography(tmp_path: Path) -> None:
    (tmp_path / "page.md").write_text("bad \u2014 dash\n", encoding="utf-8")
    result = run_check(tmp_path)
    assert result.returncode == 1
    assert "em dash found in:" in result.stderr


def test_check_text_accepts_clean_markdown(tmp_path: Path) -> None:
    (tmp_path / "page.md").write_text("Clean text.\n", encoding="utf-8")
    result = run_check(tmp_path)
    assert result.returncode == 0
    assert "Text checks passed." in result.stdout


def test_prose_rules_match_families(tmp_path: Path) -> None:
    cases = {
        "stretched-vocabulary": "We delve into the crucial details.\n",
        "importance-puffery": "The release marks a shift in design.\n",
        "superficial-analysis": "The change aligns with existing policy.\n",
        "promotional-language": "The tool boasts a simple interface.\n",
        "rigid-conclusion": "In summary, it works.\n",
        "vague-attribution": "Experts argue that caching is faster.\n",
        "chat-artifact": "I hope this helps with the release.\n",
        "negative-parallelism": "It is not just fast but reliable.\n",
    }
    for rule, content in cases.items():
        page = tmp_path / f"{rule}.md"
        page.write_text(content, encoding="utf-8")
        result = run_check(tmp_path)
        assert result.returncode == 1, rule
        assert f"Prose pattern found ({rule}):" in result.stderr, rule
        assert f"{page.name}:1:" in result.stderr, rule
        page.unlink()


def test_prose_rules_allow_neutral_technical_prose(tmp_path: Path) -> None:
    (tmp_path / "page.md").write_text(
        "The key file lives in internal/config.\n"
        "The report reflects the current state.\n"
        "The project documents challenges and future work.\n"
        "Use standard output for JSON responses.\n",
        encoding="utf-8",
    )
    result = run_check(tmp_path)
    assert result.returncode == 0
    assert "Text checks passed." in result.stdout


def test_prose_rules_ignore_fenced_code(tmp_path: Path) -> None:
    content = (
        "Clean prose.\n\n"
        "```go\nnot only does this delve into crucial details\n```\n\n"
        "~~~\nnot just code but prose\n~~~\n\n"
        "````\n```\nnot only nested\n````\n\n"
        "Still clean.\n"
    )
    (tmp_path / "page.md").write_text(content, encoding="utf-8")
    result = run_check(tmp_path)
    assert result.returncode == 0
    assert "Text checks passed." in result.stdout


def test_prose_rules_report_visible_line_after_fence(tmp_path: Path) -> None:
    (tmp_path / "page.md").write_text(
        "```\nnot only hidden\n```\nThis is not only visible.\n",
        encoding="utf-8",
    )
    result = run_check(tmp_path)
    assert result.returncode == 1
    assert "negative-parallelism" in result.stderr
    assert "page.md:4:" in result.stderr


def test_markdown_files_use_git_and_skip_ignored(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    (repo / "tracked.md").write_text("ok\n", encoding="utf-8")
    (repo / "untracked.md").write_text("ok\n", encoding="utf-8")
    (repo / "ignored.md").write_text("not only ignored\n", encoding="utf-8")
    (repo / ".gitignore").write_text("ignored.md\n", encoding="utf-8")
    subprocess.run(["git", "add", "tracked.md"], cwd=repo, check=True)
    result = run_check(repo)
    assert result.returncode == 0
    (repo / "tracked.md").write_text("not only fine\n", encoding="utf-8")
    result = run_check(repo)
    assert result.returncode == 1
    assert "tracked.md:1:" in result.stderr
    assert "ignored.md" not in result.stderr


def test_markdown_files_fallback_walk_skips_git_dir(tmp_path: Path) -> None:
    (tmp_path / ".git").mkdir()
    (tmp_path / "note.md").write_text("Clean text.\n", encoding="utf-8")
    (tmp_path / ".git" / "hidden.md").write_text("not only hidden\n", encoding="utf-8")
    result = run_check(tmp_path)
    assert result.returncode == 0
    assert "Text checks passed." in result.stdout
