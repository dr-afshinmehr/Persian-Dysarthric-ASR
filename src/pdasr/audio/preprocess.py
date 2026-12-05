from __future__ import annotations
import argparse
from pdasr.audio.stereo import prepare_tree


def main():
    p = argparse.ArgumentParser(description="Conservative stereo QC and audio derivative creation.")
    p.add_argument("--input-root", required=True); p.add_argument("--output-root", required=True)
    p.add_argument("--target-sr", type=int, default=16000); p.add_argument("--channel", type=int, default=None)
    p.add_argument("--trim-outer-silence", action="store_true",
                   help="Optional outer trim only; disabled by default and should be separately evaluated.")
    a = p.parse_args()
    n = prepare_tree(a.input_root, a.output_root, a.target_sr, a.channel, a.trim_outer_silence)
    print(f"Prepared {n} WAV files. Original files were not modified.")


if __name__ == "__main__":
    main()
