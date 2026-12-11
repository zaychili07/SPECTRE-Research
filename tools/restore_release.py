"""List and restore selected original SPECTRE release sources from publication bundles."""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import zipfile
from pathlib import Path

from unpack_archives import BundleCatalog, new_destination, parse_json, safe_relative, valid_hash

INDEX_PATH = "history/releases/member_index.json"
OBJECT_PREFIX = "history/releases/objects/"


def load_index(catalog: BundleCatalog) -> dict:
    index = parse_json(catalog.read_payload(INDEX_PATH))
    archives = index["archives"]
    if len(archives) != index["archive_count"]:
        raise ValueError("Historical release count mismatch")
    if sum(len(a["members"]) for a in archives.values()) != index["selected_paths"]:
        raise ValueError("Historical member count mismatch")
    for digest in archives:
        valid_hash(digest)
    return archives


def select(archives: dict, identifier: str) -> list:
    exact = [(key, value) for key, value in archives.items()
             if key == identifier or value["representative_name"] == identifier]
    if exact:
        return exact
    if not re.fullmatch(r"[0-9a-f]+", identifier):
        return []
    return [(key, value) for key, value in archives.items() if key.startswith(identifier)]


def checked_members(catalog: BundleCatalog, archive: dict) -> list:
    records = archive["members"]
    if not records:
        raise ValueError("This archive has no selected source members")
    seen = set()
    verified_objects = set()
    for row in records:
        relative = safe_relative(row["path"])
        folded = relative.as_posix().casefold()
        if folded in seen:
            raise ValueError(f"Duplicate or case-colliding output path: {relative}")
        seen.add(folded)
        digest = valid_hash(row["sha256"])
        if type(row["size_bytes"]) is not int or row["size_bytes"] < 0:
            raise ValueError(f"Invalid source size: {relative}")
        identity = (digest, row["size_bytes"])
        if identity not in verified_objects:
            data = catalog.read_payload(OBJECT_PREFIX + digest)
            if len(data) != row["size_bytes"] or hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Source-object checksum or size mismatch: {relative}")
            verified_objects.add(identity)
    return records


def restore(catalog: BundleCatalog, archive: dict, output: Path) -> int:
    destination = new_destination(output)
    records = checked_members(catalog, archive)
    destination.mkdir(parents=True, exist_ok=False)
    try:
        for row in records:
            target = destination / safe_relative(row["path"])
            target.parent.mkdir(parents=True, exist_ok=True)
            data = catalog.read_payload(OBJECT_PREFIX + row["sha256"])
            with target.open("xb") as sink:
                sink.write(data)
            if row.get("executable", False):
                target.chmod(0o755)
    except Exception:
        shutil.rmtree(destination)
        raise
    return len(records)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    listing = sub.add_parser("list", help="Find original release names")
    listing.add_argument("query", nargs="?", default="")
    extraction = sub.add_parser("extract", help="Restore selected public source files, without executing them")
    extraction.add_argument("release", help="Exact original filename or unique original SHA-256 prefix")
    extraction.add_argument("output", type=Path, help="A new, non-existing directory")
    args = parser.parse_args()
    try:
        with BundleCatalog() as catalog:
            archives = load_index(catalog)
            if args.command == "list":
                for digest, record in archives.items():
                    if args.query.casefold() in record["representative_name"].casefold():
                        print(f"{digest[:12]}  {len(record['members']):4d} paths  {record['representative_name']}")
                return
            matches = select(archives, args.release)
            if len(matches) != 1:
                raise ValueError(f"Found {len(matches)} matching releases; use an exact name or unique hash prefix")
            digest, archive = matches[0]
            count = restore(catalog, archive, args.output)
            print(f"Restored {count:,} source paths from {archive['representative_name']} ({digest[:12]}).")
            print("These are selected published source files. No recovered code or model was executed.")
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, RuntimeError) as exc:
        parser.exit(1, f"Restore stopped: {exc}\n")


if __name__ == "__main__":
    main()
