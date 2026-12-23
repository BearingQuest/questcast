"""The README's Development and Security checks sections keep up with the Makefile and
security.yml: every `.PHONY` target appears as `make <target>`, and the Security checks
paragraph names every job in security.yml and says how many there are.

security.yml is read as text (no YAML library is installed); job ids are the two-space keys
under the top-level `jobs:` line.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
MAKEFILE = ROOT / "Makefile"
SECURITY_WORKFLOW = ROOT / ".github" / "workflows" / "security.yml"

COUNT_WORDS = {
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
    10: "ten",
}


def phony_targets(makefile: Path = MAKEFILE) -> list[str]:
    for line in makefile.read_text(encoding="utf-8").splitlines():
        if line.startswith(".PHONY:"):
            return line.split(":", 1)[1].split()
    raise AssertionError(f"no .PHONY line in {makefile}")


def job_ids(workflow: Path = SECURITY_WORKFLOW) -> list[str]:
    ids = []
    in_jobs = False
    for line in workflow.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\S", line):
            in_jobs = line.rstrip() == "jobs:"
            continue
        match = re.match(r"^  ([\w-]+):\s*$", line)
        if in_jobs and match:
            ids.append(match.group(1))
    return ids


def security_checks_paragraph(readme: Path = README) -> str:
    text = readme.read_text(encoding="utf-8")
    match = re.search(r"^### Security checks\n\n(.*?)(?:\n\n|\Z)", text, re.MULTILINE | re.DOTALL)
    assert match, "README has no '### Security checks' section"
    return " ".join(match.group(1).split())


def undocumented_targets(readme: Path = README, makefile: Path = MAKEFILE) -> list[str]:
    text = readme.read_text(encoding="utf-8")
    return [
        target
        for target in phony_targets(makefile)
        if not re.search(rf"\bmake {re.escape(target)}(?![\w-])", text)
    ]


def security_checks_problems(
    readme: Path = README, workflow: Path = SECURITY_WORKFLOW
) -> list[str]:
    jobs = job_ids(workflow)
    paragraph = security_checks_paragraph(readme)
    problems = [f"job `{job}` is not named" for job in jobs if f"`{job}`" not in paragraph]
    word = COUNT_WORDS.get(len(jobs))
    if word is None:
        problems.append(f"no count word for {len(jobs)} jobs")
    elif f"runs {word} more checks" not in paragraph:
        problems.append(f"the count is not stated as 'runs {word} more checks'")
    return problems


def test_security_workflow_jobs_are_found() -> None:
    assert {"gitleaks", "semgrep", "pip-audit"} <= set(job_ids())


def test_every_make_target_is_documented() -> None:
    assert undocumented_targets() == []


def test_security_checks_sentence_names_every_job_and_the_count() -> None:
    assert security_checks_problems() == []


def test_helpers_catch_a_missing_target(tmp_path: Path) -> None:
    readme = tmp_path / "README.md"
    readme.write_text(README.read_text(encoding="utf-8").replace("make hooks", "make hook"))
    assert undocumented_targets(readme) == ["hooks"]


def test_helpers_catch_a_fifth_job(tmp_path: Path) -> None:
    workflow = tmp_path / "security.yml"
    workflow.write_text(SECURITY_WORKFLOW.read_text(encoding="utf-8") + "\n  extra:\n    name: x\n")
    problems = security_checks_problems(workflow=workflow)
    assert len(problems) == 2
    assert "job `extra` is not named" in problems
