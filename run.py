#!/usr/bin/env python3
"""auction-lens: Analyze art auction data for description-price correlations."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.generate_data import generate_dataset
from src.analyze import run_analysis
from src.visualize import create_charts
from src.report import build_report


def main():
    data_path = ROOT / "data" / "auction_data.csv"
    output_dir = ROOT / "output"
    output_dir.mkdir(exist_ok=True)

    print("Step 1/4: Generating synthetic auction data...")
    generate_dataset(data_path)

    print("Step 2/4: Running NLP analysis...")
    results = run_analysis(data_path)

    print("Step 3/4: Creating visualizations...")
    chart_paths = create_charts(results, output_dir)

    print("Step 4/4: Building HTML report...")
    build_report(results, chart_paths, output_dir)

    report_path = output_dir / "index.html"
    print(f"\nDone. Open {report_path} in a browser.")


if __name__ == "__main__":
    main()
