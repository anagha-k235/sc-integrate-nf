#!/usr/bin/env python
"""Render a standalone HTML report: ranked metrics table + Total-score bar chart."""
import argparse
import base64
import io
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--metrics", required=True)
    p.add_argument("--integrated", nargs="+", default=[])
    p.add_argument("--output", required=True)
    args = p.parse_args()

    df = pd.read_csv(args.metrics, index_col=0)
    df = df.apply(pd.to_numeric, errors="coerce")
    df = df.dropna(subset=["Total"])
    score_col = next((c for c in ["Total", "Overall"] if c in df.columns), df.columns[-1])
    ranked = df.sort_values(score_col, ascending=False)

    fig, ax = plt.subplots(figsize=(6, 3))
    ranked[score_col].plot.barh(ax=ax, color="#4C72B0")
    ax.invert_yaxis(); ax.set_xlabel(score_col); fig.tight_layout()
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=120); plt.close(fig)
    png = base64.b64encode(buf.getvalue()).decode()

    html = f"""<!doctype html><meta charset="utf-8">
<title>sc-integrate-nf report</title>
<style>body{{font-family:system-ui,Arial;margin:2rem;max-width:900px}}
table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #ddd;padding:6px 10px;text-align:right}}
th{{background:#f4f4f4}}td:first-child,th:first-child{{text-align:left}}</style>
<h1>Single-cell integration benchmark</h1>
<p>Methods ranked by <b>{score_col}</b> (scib-metrics). Higher is better.</p>
<img src="data:image/png;base64,{png}" style="max-width:100%">
<h2>Full metrics</h2>
{ranked.round(3).to_html()}
"""
    with open(args.output, "w") as fh:
        fh.write(html)
    print(f"[report] {args.output} (best = {ranked.index[0]})")


if __name__ == "__main__":
    main()
