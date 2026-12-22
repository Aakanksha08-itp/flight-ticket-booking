import importlib.util
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / ".github" / "hooks" / "scripts"
sys.path.insert(0, str(SCRIPTS))


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


passport_guard = load("passport_guard")
secret_guard = load("secret_guard")
bouncer = load("bouncer")
tests_on_stop = load("tests_on_stop")

# Sample values are built at runtime so the test files do not contain them.
PASSPORT_LIKE = "P" + "1234567"
SECRET_LIKE = "sk" + "-or-v1-" + "a" * 30


def test_passport_guard_denies_a_write_with_passport_pattern():
    result = passport_guard.decide(
        {"toolName": "create_file", "toolArgs": {"content": f"id {PASSPORT_LIKE}"}}
    )

    assert result["permissionDecision"] == "deny"


def test_passport_guard_ignores_read_tools():
    assert (
        passport_guard.decide(
            {"toolName": "read_file", "toolArgs": {"filePath": PASSPORT_LIKE}}
        )
        is None
    )


def test_secret_guard_denies_a_write_with_key_shaped_text():
    result = secret_guard.decide(
        {"toolName": "create_file", "toolArgs": {"content": SECRET_LIKE}}
    )

    assert result["permissionDecision"] == "deny"


def test_secret_guard_allows_ordinary_code():
    assert (
        secret_guard.decide(
            {"toolName": "create_file", "toolArgs": {"content": "print(1)"}}
        )
        is None
    )


def test_bouncer_denies_recursive_delete():
    result = bouncer.decide(
        {"toolName": "run_in_terminal", "toolArgs": {"command": "rm -rf build"}}
    )

    assert result["permissionDecision"] == "deny"


def test_bouncer_denies_force_push_but_allows_force_with_lease():
    assert bouncer.decide(
        {
            "toolName": "run_in_terminal",
            "toolArgs": {"command": "git push --force origin main"},
        }
    )
    assert (
        bouncer.decide(
            {
                "toolName": "run_in_terminal",
                "toolArgs": {"command": "git push --force-with-lease"},
            }
        )
        is None
    )


def test_bouncer_allows_ordinary_test_command():
    assert (
        bouncer.decide(
            {"toolName": "run_in_terminal", "toolArgs": {"command": "uv run pytest -q"}}
        )
        is None
    )


def test_tests_on_stop_does_not_block_twice(monkeypatch, capsys):
    monkeypatch.setattr(tests_on_stop, "read_event", lambda: {"stop_hook_active": True})

    tests_on_stop.main()

    assert capsys.readouterr().out == ""
