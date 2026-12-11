"""Verify published files, research ZIPs and archived member hashes without model loads."""
from __future__ import annotations

import argparse
import hashlib
import zipfile
from pathlib import Path

from unpack_archives import BLOCK, ROOT, BundleCatalog, parse_json, safe_relative, sha256_file, valid_hash

SOURCE_MANIFEST = "source_manifest.jsonl"
METADATA_WITHOUT_SELF_HASH = {SOURCE_MANIFEST, "omitted_payloads.jsonl", "SOURCE_CURATION_SUMMARY.json"}


def verify_published_files(root: Path) -> int:
    manifest_name = "provenance/published_files.sha256"
    lines = (root / manifest_name).read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("The publication integrity manifest is empty")
    seen = set()
    failures = []
    for line in lines:
        expected, separator, name = line.partition("  ")
        if separator != "  ":
            raise ValueError("Malformed public integrity manifest line")
        valid_hash(expected)
        relative = safe_relative(name)
        if name == manifest_name or name.casefold() in seen:
            raise ValueError(f"Duplicate or recursive integrity record: {name}")
        seen.add(name.casefold())
        path = root / relative
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"Symlink or path escaped repository root: {name}")
        try:
            if sha256_file(path) != expected:
                failures.append(name)
        except OSError:
            failures.append(name)
    if failures:
        raise ValueError("Missing or changed published files: " + ", ".join(failures[:12]))
    return len(lines)


def verify_archives(catalog: BundleCatalog) -> dict:
    expected = {}
    for line in catalog.read_payload(SOURCE_MANIFEST).splitlines():
        if not line.strip():
            continue
        row = parse_json(line)
        path = row["path"]
        safe_relative(path)
        if path in expected or path not in catalog.by_path:
            raise ValueError(f"Duplicate or absent source-manifest path: {path}")
        valid_hash(row["published_sha256"])
        expected[path] = row
    count = 0
    for bundle in catalog.bundles:
        archive = catalog.open_bundle(bundle)
        for info in archive.infolist():
            digest = hashlib.sha256()
            length = 0
            with archive.open(info) as source:
                for block in iter(lambda: source.read(BLOCK), b""):
                    digest.update(block)
                    length += len(block)
            hexdigest = digest.hexdigest()
            if info.filename in expected:
                record = expected[info.filename]
                if hexdigest != record["published_sha256"] or length != record["published_size_bytes"]:
                    raise ValueError(f"Archived member checksum or size mismatch: {info.filename}")
            elif info.filename not in METADATA_WITHOUT_SELF_HASH:
                raise ValueError(f"Member absent from source manifest: {info.filename}")
            if info.filename.startswith("history/releases/objects/"):
                if hexdigest != valid_hash(info.filename.rsplit("/", 1)[-1]):
                    raise ValueError(f"Content-addressed object hash mismatch: {info.filename}")
            count += 1
    return {"bundles": len(catalog.bundles), "members": count, "member_hashes": len(expected)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives-only", action="store_true",
                        help="Check bundle and member integrity without the top-level publication manifest")
    args = parser.parse_args()
    try:
        direct = None if args.archives_only else verify_published_files(ROOT)
        with BundleCatalog() as catalog:
            counts = verify_archives(catalog)
        if direct is not None:
            print(f"Verified {direct:,} files in the publication integrity manifest.")
        print(f"Verified {counts['bundles']:,} ZIP bundles, {counts['members']:,} contained files, "
              f"and {counts['member_hashes']:,} recorded member SHA-256 values.")
        print("Metadata without a recursive self-hash is authenticated by its enclosing bundle SHA-256.")
        print("No archived script, scientific model or fitted artifact was executed or loaded.")
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, RuntimeError) as exc:
        parser.exit(1, f"Verification stopped: {exc}\n")


if __name__ == "__main__":
    main()
