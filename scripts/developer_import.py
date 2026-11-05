"""Prepare/validate unsigned development packs. Never authenticates their publisher."""
import argparse
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

from kpack_builder.core import MAX_MANIFEST, bounded_read, canonical
from product.packrag.archive import MAX_TRANSPORT, audit_archive
from product.packrag.validation import validate_product, parse_unsigned_manifest


def prepare(source: Path, output: Path, *, version=None):
    source, output = Path(source).resolve(), Path(output).resolve()
    if output.exists():
        raise FileExistsError("Choose a new output file; previous packs are not overwritten")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="developer-import-", dir=output.parent) as temp:
        snapshot, prepared = Path(temp)/"input.kpack", Path(temp)/"prepared.kpack"
        with source.open("rb") as src, snapshot.open("xb") as dst:
            total = 0
            while block := src.read(1024 * 1024):
                total += len(block)
                if total > MAX_TRANSPORT:
                    raise ValueError("Pack exceeds transport size limit")
                dst.write(block)
        audit_archive(snapshot, allow_unsigned=True)
        with zipfile.ZipFile(snapshot) as src, zipfile.ZipFile(prepared, "w", compression=zipfile.ZIP_STORED) as dst:
            raw = bounded_read(src, "manifest.json", MAX_MANIFEST)
            manifest = parse_unsigned_manifest(raw)
            if version is not None:
                manifest["version"] = version
            for entry in src.infolist():
                if entry.filename == "manifest.sig":
                    continue
                data = canonical(manifest) if entry.filename == "manifest.json" else bounded_read(src, entry.filename, entry.file_size)
                dst.writestr(entry.filename, data)
        audit = validate_product(prepared, [], developer_mode=True, allow_unsigned_development=True)
        # Validate completely before making the new output visible; exclusive creation
        # also prevents accidental replacement when another process chooses this name.
        with output.open("xb") as dst, prepared.open("rb") as src:
            shutil.copyfileobj(src, dst)
    return dict(path=str(output), pack_id=audit["manifest"]["pack_id"], version=audit["manifest"]["version"],
                trust_basis=audit["trust_basis"], publisher_authenticated=False,
                archive_transport_sha256=audit["archive_transport_sha256"],
                note="Explicit unsigned conversion. Input signature not authenticated; publisher metadata is descriptive only.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("prepare")
    create.add_argument("pack", type=Path)
    create.add_argument("--out", type=Path, required=True)
    create.add_argument("--version", help="Optional new semantic version for the next immutable development iteration")
    check = commands.add_parser("validate")
    check.add_argument("pack", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare(args.pack, args.out, version=args.version)
    else:
        audit = validate_product(args.pack, [], developer_mode=True, allow_unsigned_development=True)
        result = {k: v for k, v in audit.items() if k != "manifest"}
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
