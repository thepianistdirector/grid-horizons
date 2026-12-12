"""Check the frozen research bundles against their recorded hashes.

This is an offline integrity smoke check, not authentication of the manifests
or a replay of the numerical results.
"""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
import re
import sys


STUDIES = {
    "benchmark": ("evidence-sha256.json", "preregistration.json",
                  "preregistration.md", "preregistration.sha256"),
    "policies": ("artifact-manifest.json", "final-package-integrity.json",
                 "identity.json", "preregistration.json"),
    "robustness": ("study-checksums.json", "runtime-identity.json",
                   "preregistration.md"),
}
SHA256 = re.compile(r"[a-f0-9]{64}")


def artifact(directory, name):
    parts = name.split("/")
    if "\\" in name or any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"{name!r}: invalid relative artifact path")
    path = directory
    for part in parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"{name!r}: expected an artifact, not a symlink")
    if not path.is_file():
        raise ValueError(f"{name!r}: missing regular file")
    return path


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def read_object(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        if not isinstance(data, dict) or not data:
            raise ValueError("expected a nonempty JSON object")
    except (OSError, ValueError, RecursionError) as exc:
        raise ValueError(f"{path.name}: {exc}") from exc
    return data


def check_study(root, name, manifest, *metadata):
    directory = root / "research" / name
    if (root / "research").is_symlink() or directory.is_symlink():
        raise ValueError("expected a study directory, not a symlink")
    recorded = read_object(artifact(directory, manifest))
    files = recorded.get("files") if name == "policies" else recorded
    if not isinstance(files, dict) or not files:
        raise ValueError(f"{manifest}: expected a nonempty file hash map")
    for filename in (*metadata, "findings.json", "report.md"):
        path = artifact(directory, filename)
        if filename not in files:
            raise ValueError(f"{manifest}: missing hash for {filename}")
        if filename.endswith(".json"):
            read_object(path)
        elif not path.read_text(encoding="utf-8").strip():
            raise ValueError(f"{filename}: empty record")

    total_bytes = 0
    for filename, digest in files.items():
        if not isinstance(digest, str) or not SHA256.fullmatch(digest):
            raise ValueError(f"{manifest}: invalid SHA-256 for {filename!r}")
        path = artifact(directory, filename)
        with path.open("rb") as stream:
            actual = file_digest(stream, "sha256").hexdigest()
            total_bytes += stream.tell()
        if actual != digest:
            raise ValueError(f"{filename!r}: SHA-256 mismatch")

    if name == "policies":
        if (recorded.get("file_count") != len(files)
                or recorded.get("file_bytes_excluding_this_manifest") != total_bytes):
            raise ValueError(f"{manifest}: file count or byte count mismatch")
        package_hashes = read_object(directory / "final-package-integrity.json")
        if set(package_hashes) != {"1.0.0rc1", "1.0.0rc2"}:
            raise ValueError("final-package-integrity.json: expected RC1 and RC2 records")
        for record in package_hashes.values():
            digest = record.get("package_sha256") if isinstance(record, dict) else None
            if not isinstance(digest, str) or not SHA256.fullmatch(digest) or record.get("unchanged") is not True:
                raise ValueError("final-package-integrity.json: invalid package record")
    elif name == "benchmark":
        checksum = directory / "preregistration.sha256"
        expected = {f"{files[filename]}  {filename}"
                    for filename in ("preregistration.json", "preregistration.md")}
        if sorted(checksum.read_text(encoding="utf-8").splitlines()) != sorted(expected):
            raise ValueError("preregistration.sha256: preregistration hashes disagree")
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                        help="path to the extracted project root")
    root = parser.parse_args().root
    failed = False
    for name, inputs in STUDIES.items():
        try:
            count = check_study(root, name, *inputs)
        except (OSError, ValueError) as exc:
            print(f"{name}: FAIL: {exc}", file=sys.stderr)
            failed = True
        else:
            print(f"{name}: OK ({count} recorded SHA-256 hashes)")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
