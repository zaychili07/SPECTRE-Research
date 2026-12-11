"""List or safely unpack the published SPECTRE research bundles; standard library only."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parents[1]
BLOCK = 1024 * 1024
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
            *(f"LPT{i}" for i in range(1, 10))}


def safe_relative(value: str) -> Path:
    """Accept one unambiguous relative POSIX path, safe on Windows and POSIX."""
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError(f"Invalid relative path: {value!r}")
    pure = PurePosixPath(value)
    parts = value.split("/")
    if (pure.is_absolute() or PureWindowsPath(value).drive or
            any(p in ("", ".", "..") for p in parts) or
            any(any(ord(c) < 32 for c in p) or ":" in p or p.endswith((".", " "))
                or p.split(".", 1)[0].upper() in RESERVED for p in parts)):
        raise ValueError(f"Unsafe relative path: {value!r}")
    return Path(*parts)


def valid_hash(value: str) -> str:
    if not isinstance(value, str) or not SHA256.fullmatch(value):
        raise ValueError("Expected a lowercase SHA-256 value")
    return value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(BLOCK), b""):
            digest.update(block)
    return digest.hexdigest()


def unique_json(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}")
        result[key] = value
    return result


def parse_json(data: bytes | str) -> dict:
    return json.loads(data, object_pairs_hook=unique_json)


def new_destination(output: Path) -> Path:
    if output.is_symlink() or output.exists():
        raise ValueError(f"Output must be a new directory: {output}")
    destination = output.resolve()
    if destination.exists():
        raise ValueError(f"Output must be a new directory: {destination}")
    return destination


class BundleCatalog:
    """Authenticated ZIP access shared by the three publication utilities."""

    def __init__(self, root: Path = ROOT):
        self.root = root.resolve()
        self.archive_dir = self.root / "archives"
        self.metadata = parse_json((self.archive_dir / "manifest.json").read_bytes())
        self.bundles = self.metadata["bundles"]
        self.by_path = {}
        self._opened = {}
        self.parts = {}
        parts_manifest = self.archive_dir / "parts_manifest.json"
        if parts_manifest.exists():
            part_metadata = parse_json(parts_manifest.read_bytes())
            for entry in part_metadata["bundles"]:
                if entry["filename"] in self.parts:
                    raise ValueError("Duplicate split-bundle manifest entry")
                self.parts[entry["filename"]] = entry
        names = set()
        path_names = set()
        for bundle in self.bundles:
            filename = bundle["filename"]
            relative = safe_relative(filename)
            if len(relative.parts) != 1 or relative.suffix != ".zip":
                raise ValueError(f"Invalid bundle filename: {filename}")
            if filename.casefold() in names:
                raise ValueError(f"Duplicate bundle filename: {filename}")
            names.add(filename.casefold())
            valid_hash(bundle["sha256"])
            if type(bundle["size_bytes"]) is not int or bundle["size_bytes"] < 0:
                raise ValueError(f"Invalid bundle size: {filename}")
            paths = bundle["paths"]
            if not isinstance(paths, list) or len(paths) != bundle["file_count"]:
                raise ValueError(f"Bundle path count mismatch: {filename}")
            for path in paths:
                safe_relative(path)
                if path.casefold() in path_names:
                    raise ValueError(f"Duplicate or case-colliding member path: {path}")
                path_names.add(path.casefold())
                self.by_path[path] = bundle
            path_digest = hashlib.sha256(("\n".join(paths) + "\n").encode("utf-8")).hexdigest()
            if path_digest != valid_hash(bundle["paths_sha256"]):
                raise ValueError(f"Bundle path-list hash mismatch: {filename}")
        if len(self.bundles) != self.metadata["bundle_count"]:
            raise ValueError("Bundle count mismatch")
        if len(self.by_path) != self.metadata["total_published_files"]:
            raise ValueError("Published member count mismatch")
        if sum(b["size_bytes"] for b in self.bundles) != self.metadata["total_bundle_bytes"]:
            raise ValueError("Total bundle byte count mismatch")

    def __enter__(self) -> BundleCatalog:
        return self

    def __exit__(self, *_exc) -> None:
        for archive, source in self._opened.values():
            archive.close()
            source.close()
        self._opened.clear()

    def open_bundle(self, bundle: dict) -> zipfile.ZipFile:
        filename = bundle["filename"]
        if filename in self._opened:
            return self._opened[filename][0]
        path = self.archive_dir / safe_relative(filename)
        if path.is_symlink() or not path.resolve().is_relative_to(self.root):
            raise ValueError(f"Symlinked or unsafe bundle: {filename}")
        if path.is_file():
            source = path.open("rb")
        else:
            source = self.assemble_parts(bundle)
        archive = None
        try:
            digest = hashlib.sha256()
            count = 0
            for block in iter(lambda: source.read(BLOCK), b""):
                digest.update(block)
                count += len(block)
            if count != bundle["size_bytes"] or digest.hexdigest() != bundle["sha256"]:
                raise ValueError(f"Bundle checksum or size mismatch: {filename}")
            source.seek(0)
            archive = zipfile.ZipFile(source)
            infos = archive.infolist()
            if [info.filename for info in infos] != bundle["paths"]:
                raise ValueError(f"ZIP members differ from the manifest: {filename}")
            for info in infos:
                safe_relative(info.filename)
                mode = info.external_attr >> 16
                if (info.is_dir() or info.flag_bits & 1 or
                        stat.S_IFMT(mode) not in (0, stat.S_IFREG)):
                    raise ValueError(f"Unsupported ZIP member type: {info.filename}")
            self._opened[filename] = (archive, source)
            return archive
        except Exception:
            if archive is not None:
                archive.close()
            source.close()
            raise

    def assemble_parts(self, bundle: dict):
        """Stream verified binary chunks into a temporary ZIP; do not execute content."""
        filename = bundle["filename"]
        entry = self.parts.get(filename)
        if entry is None:
            raise ValueError(f"Missing bundle or binary parts: {filename}")
        if entry["sha256"] != bundle["sha256"] or entry["size_bytes"] != bundle["size_bytes"]:
            raise ValueError(f"Split-bundle metadata mismatch: {filename}")
        source = tempfile.TemporaryFile(mode="w+b")
        seen = set()
        length = 0
        try:
            for number, part in enumerate(entry["parts"], 1):
                relative = safe_relative(part["path"])
                expected_path = Path("parts") / filename / f"part-{number:04d}.bin"
                if relative != expected_path or part["path"].casefold() in seen:
                    raise ValueError(f"Invalid or repeated bundle part: {part['path']}")
                seen.add(part["path"].casefold())
                valid_hash(part["sha256"])
                if type(part["size_bytes"]) is not int or not 0 < part["size_bytes"] <= 524288:
                    raise ValueError(f"Invalid part size: {part['path']}")
                file = self.archive_dir / relative
                if file.is_symlink() or not file.is_file() or not file.resolve().is_relative_to(self.root):
                    raise ValueError(f"Missing or unsafe bundle part: {part['path']}")
                digest = hashlib.sha256()
                count = 0
                with file.open("rb") as chunk:
                    for block in iter(lambda: chunk.read(BLOCK), b""):
                        count += len(block)
                        if count > part["size_bytes"]:
                            raise ValueError(f"Part exceeds expected size: {part['path']}")
                        digest.update(block)
                        source.write(block)
                if count != part["size_bytes"] or digest.hexdigest() != part["sha256"]:
                    raise ValueError(f"Bundle part checksum or size mismatch: {part['path']}")
                length += count
            if not seen or length != bundle["size_bytes"]:
                raise ValueError(f"Split-bundle size mismatch: {filename}")
            source.seek(0)
            return source
        except Exception:
            source.close()
            raise

    def read_payload(self, path: str) -> bytes:
        safe_relative(path)
        if path not in self.by_path:
            raise ValueError(f"Member not in the bundle manifest: {path}")
        return self.open_bundle(self.by_path[path]).read(path)

    def check_bundle_crc(self, bundle: dict) -> None:
        archive = self.open_bundle(bundle)
        for info in archive.infolist():
            with archive.open(info) as source:
                for _block in iter(lambda: source.read(BLOCK), b""):
                    pass

    def select_bundles(self, identifier: str) -> list:
        if identifier == "all":
            return self.bundles
        matches = [b for b in self.bundles if b["filename"] == identifier]
        if len(matches) != 1:
            raise ValueError("Choose 'all' or an exact bundle filename from the list command")
        return matches

    def extract(self, selected: list, output: Path) -> int:
        destination = new_destination(output)
        for bundle in selected:
            self.check_bundle_crc(bundle)
        destination.mkdir(parents=True, exist_ok=False)
        count = 0
        try:
            for bundle in selected:
                archive = self.open_bundle(bundle)
                for info in archive.infolist():
                    target = destination / safe_relative(info.filename)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(info) as source, target.open("xb") as sink:
                        shutil.copyfileobj(source, sink, BLOCK)
                    count += 1
        except Exception:
            shutil.rmtree(destination)
            raise
        return count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List bundle filenames, byte sizes and member counts")
    extract = sub.add_parser("extract", help="Verify bundles and unpack into a new directory")
    extract.add_argument("bundle", help="An exact bundle filename, or all")
    extract.add_argument("output", type=Path, help="A new, non-existing directory")
    args = parser.parse_args()
    try:
        with BundleCatalog() as catalog:
            if args.command == "list":
                for bundle in catalog.bundles:
                    print(f"{bundle['filename']}  {bundle['file_count']:,} files  {bundle['size_bytes']:,} bytes")
                return
            count = catalog.extract(catalog.select_bundles(args.bundle), args.output)
            print(f"Verified and unpacked {count:,} archived files into {args.output}.")
            print("No archived script, scientific model or fitted artifact was executed or loaded.")
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, RuntimeError) as exc:
        parser.exit(1, f"Unpack stopped: {exc}\n")


if __name__ == "__main__":
    main()
