"""Offline evidence gates. Never import or execute candidate code here."""
from hashlib import sha256
from pathlib import Path


def substitution(original: bytes, before: bytes, candidate: bytes, kind: str) -> bytes:
    if not before or original.count(before) != 1 or not candidate.strip():
        raise ValueError("missing, ambiguous or empty replacement")
    if kind not in {"file", "function"} or (kind == "file" and original != before):
        raise ValueError("wrong target boundary")
    result = original.replace(before, candidate, 1)
    if result == original:
        raise ValueError("unchanged")
    compile(result, "<modified module>", "exec")
    return result


def verify_run(target: Path, expected: bytes, ids, *, changed, loaded_path,
               loaded_digest, reports, exit_code, target_executed):
    """Require one call and successful setup/teardown per exact node ID."""
    if set(changed) != {target} or target.is_symlink() or target.read_bytes() != expected:
        raise ValueError("unexpected changes")
    if (Path(loaded_path).resolve(strict=True) != target.resolve(strict=True)
            or loaded_digest != sha256(expected).hexdigest() or target_executed is not True):
        raise ValueError("target execution unverified")
    ids = list(ids)
    required = [(node, phase, "passed") for node in ids
                for phase in ("setup", "call", "teardown")]
    if (exit_code != 0 or not ids or len(ids) != len(set(ids))
            or sorted(map(tuple, reports)) != sorted(required)):
        raise ValueError("incomplete or unsuccessful test run")
