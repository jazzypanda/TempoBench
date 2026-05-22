#!/usr/bin/env python
"""Download Temporal-SHD/SSC files from Zenodo and write a manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

from tqdm import tqdm

from tempobench.data.temporal_speech import TEMPORAL_SPEECH_FILES


def md5sum(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, path: Path, overwrite: bool = False) -> None:
    if path.exists() and not overwrite:
        print(f"exists: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(url) as response:
        total = int(response.headers.get("Content-Length", 0))
        with path.open("wb") as f, tqdm(total=total, unit="B", unit_scale=True, desc=path.name) as bar:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                f.write(chunk)
                bar.update(len(chunk))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("datasets/raw/temporal-shd"))
    parser.add_argument("--datasets", nargs="+", default=["shd_norm"], choices=sorted(TEMPORAL_SPEECH_FILES))
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--manifest", type=Path, default=None)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    records = []
    for name in args.datasets:
        meta = TEMPORAL_SPEECH_FILES[name]
        path = args.root / str(meta["filename"])
        download(str(meta["url"]), path, overwrite=args.overwrite)
        observed_md5 = md5sum(path)
        expected_md5 = str(meta["md5"])
        status = "OK" if observed_md5 == expected_md5 else "MD5_MISMATCH"
        print(f"{name}: {status} md5={observed_md5}")
        if status != "OK":
            raise RuntimeError(f"MD5 mismatch for {path}: expected {expected_md5}, got {observed_md5}")
        records.append(
            {
                "name": name,
                "filename": meta["filename"],
                "url": meta["url"],
                "path": str(path),
                "md5": observed_md5,
                "bytes": path.stat().st_size,
                "downloaded_at": datetime.now(timezone.utc).isoformat(),
            }
        )
    manifest = args.manifest or args.root / "manifest.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps({"datasets": records}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"manifest={manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
