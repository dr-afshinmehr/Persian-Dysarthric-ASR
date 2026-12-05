from __future__ import annotations
import argparse
from pathlib import Path
from pdasr.data.manifest import read_manifest, write_manifest


def remap_paths(rows, source_root, processed_root):
    src=Path(source_root).expanduser().resolve()
    dst=Path(processed_root).expanduser().resolve()
    for row in rows:
        old=Path(row["audio_path"]).expanduser().resolve()
        try:
            rel=old.relative_to(src)
        except ValueError as exc:
            raise ValueError(f"Manifest path is outside source root: {old}") from exc
        row["audio_path"]=str(dst/rel)
    return rows


def main():
    p=argparse.ArgumentParser(description="Create a processed-audio manifest without changing the source manifest.")
    p.add_argument("--input",required=True); p.add_argument("--source-root",required=True)
    p.add_argument("--processed-root",required=True); p.add_argument("--output",required=True)
    a=p.parse_args()
    rows=remap_paths(read_manifest(a.input),a.source_root,a.processed_root)
    write_manifest(rows,a.output)
    print(f"Remapped {len(rows)} rows into {a.output}")


if __name__=="__main__": main()
