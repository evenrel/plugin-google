"""Package reviewed bytes and a detached signature with the public EvenRel CLI."""

import argparse
import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path

from check import raw, reviewed, version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-key", required=True, type=Path)
    parser.add_argument("--signature", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.signature.is_symlink() or not args.signature.is_file() or args.signature.stat().st_size > 128:
        parser.error("Provide a detached Ed25519 signature file")

    files = {"plugin.json": raw, "plugin.sig": args.signature.read_bytes()}
    # Only package bytes the CLI actually verified. Never read a signing seed.
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        for name, data in files.items():
            (temp / name).write_bytes(data)
        process = subprocess.run(
            ["evenrel", "plugin", "verify", str(temp / "plugin.json"),
             "--public-key", str(args.public_key), "--signature", str(temp / "plugin.sig"), "--json"],
            stdout=subprocess.PIPE, check=True,
        )
    report = json.loads(process.stdout)
    if report["id"] != reviewed["id"] or report["version"] != version:
        parser.error("The verified identity differs from the reviewed manifest")
    files["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in files.items()
    ).encode("ascii")
    with zipfile.ZipFile(args.output, "x") as bundle:
        for name, data in files.items():
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
