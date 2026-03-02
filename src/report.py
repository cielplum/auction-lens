"""Build the final HTML report from analysis results."""

import base64
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent.parent


def _encode_image(path):
    """Read a PNG and return its base64 encoding."""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def build_report(results, chart_paths, output_dir):
    """Render the Jinja2 template and write index.html."""
    output_dir = Path(output_dir)

    css_path = ROOT / "static" / "style.css"
    css = css_path.read_text(encoding="utf-8")

    charts_b64 = {}
    for name, path in chart_paths.items():
        if path and Path(path).exists():
            charts_b64[name] = _encode_image(path)

    df = results["df"]
    sample = df.sample(n=min(15, len(df)), random_state=42)
    sample = sample.sort_values("lot_number")
    sample_rows = sample.to_dict("records")

    medium_rows = results["medium_stats"].to_dict("records")

    keyword_rows = []
    if not results["keyword_df"].empty:
        keyword_rows = results["keyword_df"].head(20).to_dict("records")

    env = Environment(
        loader=FileSystemLoader(str(ROOT / "templates")),
        autoescape=False,
    )
    env.filters["commaformat"] = lambda v: f"{v:,.0f}"
    env.filters["ratio"] = lambda v: f"{v:.2f}"
    template = env.get_template("report.html")

    html = template.render(
        css=css,
        summary=results["summary"],
        charts=charts_b64,
        medium_rows=medium_rows,
        keyword_rows=keyword_rows,
        sample_rows=sample_rows,
    )

    out_path = output_dir / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"  Report written to {out_path}")

    for chart_file in output_dir.glob("chart_*.png"):
        chart_file.unlink()
    print("  Cleaned up intermediate chart files.")

    return out_path
