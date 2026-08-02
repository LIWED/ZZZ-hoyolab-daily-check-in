from pathlib import Path
import os
import subprocess
import sys

import pytest

from zzz_checkin.credentials import CredentialError, load_cookie, save_cookie


def test_saved_cookie_round_trips_without_plaintext(tmp_path: Path) -> None:
    """Removing DPAPI encryption would expose the session cookie on disk."""
    cookie_path = tmp_path / "cookie.bin"

    def protect(value: bytes) -> bytes:
        return b"protected:" + value[::-1]

    def unprotect(value: bytes) -> bytes:
        assert value.startswith(b"protected:")
        return value[len(b"protected:") :][::-1]

    save_cookie("ltoken=secret-value; ltuid=123", cookie_path, protect=protect)

    assert load_cookie(cookie_path, unprotect=unprotect) == "ltoken=secret-value; ltuid=123"
    assert b"secret-value" not in cookie_path.read_bytes()


def test_missing_cookie_raises_actionable_error(tmp_path: Path) -> None:
    """Removing the missing-file guard would make scheduled failures opaque."""
    with pytest.raises(CredentialError, match="Run setup"):
        load_cookie(tmp_path / "missing.bin")


def test_module_imports_when_pywin32_is_unavailable(tmp_path: Path) -> None:
    """Reintroducing a pywin32 import would break Conda installations missing its DLLs."""
    (tmp_path / "win32crypt.py").write_text("raise ImportError('blocked for test')\n")
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(tmp_path) + os.pathsep + str(Path("src").resolve())

    completed = subprocess.run(
        [sys.executable, "-c", "import zzz_checkin.credentials; print('OK')"],
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr
