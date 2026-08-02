"""Current-user encrypted storage for the HoYoLAB session cookie."""

import os
import stat
import ctypes
from ctypes import wintypes
from pathlib import Path
from typing import Callable, Optional


class CredentialError(RuntimeError):
    """Raised when a local session credential cannot be loaded."""


class _DataBlob(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


_crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_crypt32.CryptProtectData.argtypes = [
    ctypes.POINTER(_DataBlob), wintypes.LPCWSTR, ctypes.c_void_p, ctypes.c_void_p,
    ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(_DataBlob),
]
_crypt32.CryptProtectData.restype = wintypes.BOOL
_crypt32.CryptUnprotectData.argtypes = [
    ctypes.POINTER(_DataBlob), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
    ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(_DataBlob),
]
_crypt32.CryptUnprotectData.restype = wintypes.BOOL
_kernel32.LocalFree.argtypes = [ctypes.c_void_p]
_kernel32.LocalFree.restype = ctypes.c_void_p


def _to_blob(value: bytes):
    buffer = ctypes.create_string_buffer(value)
    return _DataBlob(len(value), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char))), buffer


def _read_blob(blob: _DataBlob) -> bytes:
    try:
        return ctypes.string_at(blob.pbData, blob.cbData)
    finally:
        if blob.pbData:
            _kernel32.LocalFree(blob.pbData)


def _protect(value: bytes) -> bytes:
    source, _source_buffer = _to_blob(value)
    target = _DataBlob()
    if not _crypt32.CryptProtectData(ctypes.byref(source), "ZZZ HoYoLAB Cookie", None, None, None, 0, ctypes.byref(target)):
        raise ctypes.WinError(ctypes.get_last_error())
    return _read_blob(target)


def _unprotect(value: bytes) -> bytes:
    source, _source_buffer = _to_blob(value)
    target = _DataBlob()
    if not _crypt32.CryptUnprotectData(ctypes.byref(source), None, None, None, None, 0, ctypes.byref(target)):
        raise ctypes.WinError(ctypes.get_last_error())
    return _read_blob(target)


def save_cookie(
    cookie: str, path: Path, protect: Optional[Callable[[bytes], bytes]] = None
) -> None:
    """Encrypt *cookie* for the current Windows user and write it to *path*."""
    if not cookie.strip():
        raise CredentialError("Cookie cannot be empty")

    encrypt = protect or _protect
    try:
        encrypted = encrypt(cookie.encode("utf-8"))
    except Exception as exc:
        raise CredentialError("Could not protect the local cookie.") from exc
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encrypted)
    try:
        os.chmod(path, stat.S_IREAD | stat.S_IWRITE)
    except OSError:
        pass


def load_cookie(
    path: Path, unprotect: Optional[Callable[[bytes], bytes]] = None
) -> str:
    """Return the current-user decrypted cookie stored at *path*."""
    if not path.is_file():
        raise CredentialError("Cookie not found. Run setup first.")
    try:
        decrypt = unprotect or _unprotect
        return decrypt(path.read_bytes()).decode("utf-8")
    except Exception as exc:
        raise CredentialError("Could not decrypt the local cookie. Run setup again.") from exc
