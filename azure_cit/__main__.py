from __future__ import annotations

import argparse
import json
import sys

from azure_cit.ingest import ingest_all
from azure_cit.quality import evaluate
from azure_cit.quality import format_report as format_quality
from azure_cit.samples import write_sample_csvs
from azure_cit.scan import format_report as format_scan
from azure_cit.scan import scan_tree
from azure_cit.transform import transform_all


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m azure_cit",
        description="Local two-layer lake for the Chris In Tech Azure AdventureWorks project.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("generate", help="Rewrite data/samples/SalesLT CSVs from the in-repo seed.")
    sub.add_parser("ingest", help="Copy samples into lake/layer1/raw as parquet.")
    sub.add_parser("transform", help="Curate layer1 into lake/layer2 (tables + star schema).")
    sub.add_parser("quality", help="Run layer1/layer2 quality gates.")
    sub.add_parser("scan", help="Fail if secrets appear in the tree.")
    run = sub.add_parser("run", help="generate + ingest + transform + quality + scan")
    run.add_argument("--json", action="store_true", help="Print a JSON summary.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "generate":
        paths = write_sample_csvs()
        print(f"wrote {len(paths)} sample CSVs")
        return 0
    if args.command == "ingest":
        counts = ingest_all()
        print("layer1 " + json.dumps(counts, sort_keys=True))
        return 0
    if args.command == "transform":
        counts = transform_all()
        print("layer2 " + json.dumps(counts, sort_keys=True))
        return 0
    if args.command == "quality":
        report = evaluate()
        print(format_quality(report))
        return 0 if report.ok else 1
    if args.command == "scan":
        report = scan_tree()
        print(format_scan(report))
        return 0 if report.ok else 1
    if args.command == "run":
        write_sample_csvs()
        layer1 = ingest_all()
        layer2 = transform_all()
        quality = evaluate()
        scan = scan_tree()
        summary = {
            "layer1": layer1,
            "layer2": layer2,
            "quality_ok": quality.ok,
            "scan_ok": scan.ok,
            "fact_sales": layer2.get("fact_sales"),
        }
        if getattr(args, "json", False):
            print(json.dumps(summary, indent=2, sort_keys=True))
        else:
            print("layer1 " + json.dumps(layer1, sort_keys=True))
            print("layer2 " + json.dumps(layer2, sort_keys=True))
            print(format_quality(quality))
            print(format_scan(scan))
        return 0 if quality.ok and scan.ok else 1
    raise SystemExit(2)


if __name__ == "__main__":
    sys.exit(main())
