"""`make db` keeps every credential file private from the moment it exists."""

from __future__ import annotations

import importlib.util
import os
import signal
import stat
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from invoice_triage import local_pg

ROOT = Path(__file__).resolve().parent.parent


def _mode(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


@pytest.fixture()
def rights_come_from_creation(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Use the widest umask and refuse every later change of rights.

    The rights seen in a test are then the rights the file was created with.
    """

    def refuse(*args: object, **kwargs: object) -> None:
        raise AssertionError("the rights of a file must come from its creation")

    monkeypatch.setattr(os, "chmod", refuse)
    monkeypatch.setattr(os, "fchmod", refuse)
    monkeypatch.setattr(Path, "chmod", refuse)
    previous = os.umask(0)
    yield
    os.umask(previous)


def test_make_db_creates_private_credential_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    rights_come_from_creation: None,
) -> None:
    spec = importlib.util.spec_from_file_location("dev_pg", ROOT / "scripts/dev_pg.py")
    assert spec is not None and spec.loader is not None
    dev_pg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dev_pg)

    pgdata = tmp_path / "pgdata"
    pwfile = tmp_path / "pgdata.initdb-password"
    env_files = [tmp_path / ".env", tmp_path / ".env.setup"]
    older_files = [*env_files, pwfile]
    for path in older_files:
        path.write_text("older copy", encoding="utf-8")
        assert _mode(path) == 0o666
    open_before = [path.open(encoding="utf-8") for path in older_files]

    modes_at_initdb: list[int] = []
    run = subprocess.run

    def observe(command: list[str], **kwargs: Any) -> Any:
        if command[0].endswith("initdb"):
            modes_at_initdb.append(_mode(pwfile))
        return run(command, **kwargs)

    def interrupt() -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(subprocess, "run", observe)
    monkeypatch.setattr(signal, "pause", interrupt)
    monkeypatch.setattr(dev_pg, "ROOT", tmp_path)
    port = str(local_pg.find_free_port())
    monkeypatch.setattr(
        sys, "argv", ["dev_pg.py", "--pgdata", str(pgdata), "--port", port]
    )

    dev_pg.main()

    assert modes_at_initdb == [0o600]
    assert not pwfile.exists()
    assert _mode(pgdata / "superuser_password") == 0o600
    assert [_mode(path) for path in env_files] == [0o600, 0o600]
    assert "INTAKE_DSN=" in env_files[0].read_text(encoding="utf-8")
    assert "ADMIN_DSN=" in env_files[1].read_text(encoding="utf-8")
    for handle in open_before:
        with handle:
            assert handle.read() == "older copy"
