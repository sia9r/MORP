# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ONECLICK-LAUNCHER-TESTS-V101-0001

from __future__ import annotations

from metaheuristic_lab import launcher


def test_platform_venv_interpreter_paths(tmp_path):
    assert launcher._venv_python(tmp_path, windows=True) == (
        tmp_path / ".venv" / "Scripts" / "python.exe"
    )
    assert launcher._venv_python(tmp_path, windows=False) == (
        tmp_path / ".venv" / "bin" / "python"
    )


def test_frontend_fingerprint_changes_with_package_manifests(tmp_path):
    (tmp_path / "package.json").write_text('{"dependencies":{"react":"18.3.1"}}', encoding="utf-8")
    before = launcher._frontend_fingerprint(tmp_path)
    (tmp_path / "package-lock.json").write_text('{"lockfileVersion":3}', encoding="utf-8")
    after = launcher._frontend_fingerprint(tmp_path)
    assert before != after


def test_frontend_dependencies_require_react_type_packages(tmp_path):
    modules = tmp_path / "node_modules"
    required_files = (
        modules / "vite" / "package.json",
        modules / "typescript" / "package.json",
        modules / "react" / "package.json",
        modules / "@types" / "react" / "index.d.ts",
        modules / "@types" / "react-dom" / "index.d.ts",
    )
    (tmp_path / "package.json").write_text('{"name":"morp-web"}', encoding="utf-8")
    for path in required_files:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}", encoding="utf-8")

    marker = modules / ".morp-install-fingerprint"
    marker.write_text(launcher._frontend_fingerprint(tmp_path), encoding="utf-8")
    assert launcher._frontend_dependencies_ready(tmp_path)

    required_files[2].unlink()
    assert not launcher._frontend_dependencies_ready(tmp_path)


def test_windows_npm_commands_use_cmd_shell():
    command = launcher._npm_command(["install"], windows=True)
    assert command == ["cmd.exe", "/d", "/c", "npm", "install"]


def test_unix_npm_commands_use_npm_executable(monkeypatch):
    monkeypatch.setattr(launcher, "_find_npm", lambda: "/usr/bin/npm")
    assert launcher._npm_command(["install"], windows=False) == ["/usr/bin/npm", "install"]


def test_one_click_entry_points_are_included_in_source_tree():
    assert (launcher.PROJECT_ROOT / "Start MORP.bat").is_file()
    assert (launcher.PROJECT_ROOT / "Start MORP.command").is_file()
    assert (launcher.PROJECT_ROOT / "start_morp.sh").is_file()
    assert (launcher.PROJECT_ROOT / "morp-start-windows.bat").is_file()
    assert (launcher.PROJECT_ROOT / "morp-start-macos.command").is_file()
    assert (launcher.PROJECT_ROOT / "morp-start-linux.sh").is_file()
    assert (launcher.PROJECT_ROOT / "morp-stop-windows.bat").is_file()
    assert (launcher.PROJECT_ROOT / "morp-stop-macos.command").is_file()
    assert (launcher.PROJECT_ROOT / "morp-stop-linux.sh").is_file()


def test_python_and_frontend_manifests_include_launcher_dependencies():
    import json

    package = json.loads((launcher.PROJECT_ROOT / "apps/web/package.json").read_text(encoding="utf-8"))
    assert "@types/react" in package["devDependencies"]
    assert "@types/react-dom" in package["devDependencies"]
    assert (launcher.PROJECT_ROOT / "pyproject.toml").is_file()


def test_cec_provider_ready_requires_pinned_distribution_and_import(monkeypatch):
    monkeypatch.setattr(launcher.importlib.metadata, "version", lambda name: "2026.0")
    monkeypatch.setattr(launcher.importlib, "import_module", lambda name: object())
    assert launcher._cec_provider_ready() is True


def test_cec_provider_install_uses_project_extra_after_user_approval(monkeypatch):
    import builtins
    import types

    readiness = iter([False, True])
    monkeypatch.setattr(launcher, "_cec_provider_ready", lambda: next(readiness))
    monkeypatch.setattr(builtins, "input", lambda prompt: "y")

    class InteractiveStdin:
        @staticmethod
        def isatty():
            return True

    monkeypatch.setattr(launcher.sys, "stdin", InteractiveStdin())
    calls = []

    def fake_run(command, **kwargs):
        calls.append(command)
        return types.SimpleNamespace(returncode=0)

    monkeypatch.setattr(launcher.subprocess, "run", fake_run)
    assert launcher._ensure_cec_provider() == 0
    assert calls == [[launcher.sys.executable, "-m", "pip", "install", "-e", ".[cec]"]]


def test_cec_provider_install_can_be_declined_without_blocking_morp(monkeypatch):
    import builtins

    monkeypatch.setattr(launcher, "_cec_provider_ready", lambda: False)
    monkeypatch.setattr(builtins, "input", lambda prompt: "n")

    class InteractiveStdin:
        @staticmethod
        def isatty():
            return True

    monkeypatch.setattr(launcher.sys, "stdin", InteractiveStdin())
    monkeypatch.setattr(launcher.subprocess, "run", lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("must not install")))
    assert launcher._ensure_cec_provider() == 0


def test_cec_provider_install_failure_does_not_block_morp(monkeypatch):
    import builtins
    import types

    monkeypatch.setattr(launcher, "_cec_provider_ready", lambda: False)
    monkeypatch.setattr(builtins, "input", lambda prompt: "y")

    class InteractiveStdin:
        @staticmethod
        def isatty():
            return True

    monkeypatch.setattr(launcher.sys, "stdin", InteractiveStdin())
    monkeypatch.setattr(launcher.subprocess, "run", lambda *args, **kwargs: types.SimpleNamespace(returncode=1))
    assert launcher._ensure_cec_provider() == 0


def test_stop_scripts_and_python_stop_module_are_included():
    from metaheuristic_lab import stop
    assert (launcher.PROJECT_ROOT / "morp-stop-windows.bat").is_file()
    assert (launcher.PROJECT_ROOT / "morp-stop-macos.command").is_file()
    assert (launcher.PROJECT_ROOT / "morp-stop-linux.sh").is_file()
    assert callable(stop.main)
