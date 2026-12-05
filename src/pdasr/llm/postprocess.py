from __future__ import annotations
import argparse, csv
from pathlib import Path


def review_hypotheses(input_csv: str, output_csv: str, model: str = "gpt-4.1-mini"):
    """Text-only optional cleanup. It does not access audio or alter references."""
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError('Install optional dependency: pip install -e ".[llm]"') from exc
    client = OpenAI()
    with Path(input_csv).open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        hypothesis = (row.get("prediction_text") or "").strip()
        if not hypothesis:
            row["postprocessed_text"] = ""
            continue
        response = client.responses.create(
            model=model,
            instructions=("You are an ASR hypothesis editor. Correct only obvious orthographic/spacing "
                          "errors while preserving the words, dialect, disfluencies, repetitions and meaning. "
                          "Do not invent missing words. Return only the revised hypothesis. This is not ground truth."),
            input=hypothesis,
        )
        row["postprocessed_text"] = response.output_text.strip()
    target=Path(output_csv); target.parent.mkdir(parents=True,exist_ok=True)
    fields=list(rows[0]) if rows else ["prediction_text","postprocessed_text"]
    with target.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    return len(rows)


def main():
    p=argparse.ArgumentParser(); p.add_argument("--input",required=True); p.add_argument("--output",required=True)
    p.add_argument("--model",default="gpt-4.1-mini"); a=p.parse_args()
    print(f"Processed {review_hypotheses(a.input,a.output,a.model)} rows")


if __name__=="__main__": main()
