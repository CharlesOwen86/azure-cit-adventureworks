"""Quality gates for layer1 raw and layer2 curated. Used locally and in CI."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from azure_cit.catalog import TABLES
from azure_cit.naming import to_snake
from azure_cit.paths import layer1_table_dir, layer2_table_dir
from azure_cit.samples import TABLE_ROWS


@dataclass
class Gate:
    name: str
    ok: bool
    detail: str


@dataclass
class QualityReport:
    gates: list[Gate] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return all(gate.ok for gate in self.gates)

    def add(self, name: str, ok: bool, detail: str) -> None:
        self.gates.append(Gate(name, ok, detail))


def _read_parquet(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(path)
    return pd.read_parquet(path)


def evaluate() -> QualityReport:
    report = QualityReport()
    for spec in TABLES:
        layer1 = layer1_table_dir("SalesLT", spec.name) / f"{spec.name}.parquet"
        try:
            raw = _read_parquet(layer1)
        except FileNotFoundError:
            report.add(f"layer1.{spec.name}", False, "missing parquet")
            continue
        expected = len(TABLE_ROWS[spec.name])
        report.add(
            f"layer1.{spec.name}.rows",
            len(raw) == expected,
            f"{len(raw)} vs {expected}",
        )

        curated_path = layer2_table_dir(spec.name) / f"{spec.name}.parquet"
        try:
            curated = _read_parquet(curated_path)
        except FileNotFoundError:
            report.add(f"layer2.{spec.name}", False, "missing parquet")
            continue
        pk = [to_snake(col) for col in spec.primary_key]
        missing_pk = curated[pk].isna().any(axis=1).sum()
        report.add(f"layer2.{spec.name}.pk_not_null", int(missing_pk) == 0, f"null pk rows={missing_pk}")
        dupes = int(curated.duplicated(subset=pk).sum())
        report.add(f"layer2.{spec.name}.pk_unique", dupes == 0, f"duplicate pk rows={dupes}")
        snake_cols = {to_snake(col) for col in curated.columns}
        report.add(
            f"layer2.{spec.name}.snake_case",
            snake_cols == set(curated.columns),
            ",".join(sorted(set(curated.columns) - snake_cols)),
        )

    fact_path = layer2_table_dir("fact_sales") / "fact_sales.parquet"
    dim_product_path = layer2_table_dir("dim_product") / "dim_product.parquet"
    dim_customer_path = layer2_table_dir("dim_customer") / "dim_customer.parquet"
    try:
        fact = _read_parquet(fact_path)
        products = _read_parquet(dim_product_path)
        customers = _read_parquet(dim_customer_path)
    except FileNotFoundError as exc:
        report.add("star_schema", False, f"missing {exc}")
        return report

    report.add("fact_sales.not_empty", len(fact) > 0, f"rows={len(fact)}")
    # Cancelled SO71703 (one line) must not reach the fact.
    cancelled_in_fact = int((fact["sales_order_id"] == 71703).sum()) if "sales_order_id" in fact.columns else -1
    report.add("fact_sales.excludes_cancelled", cancelled_in_fact == 0, f"cancelled_rows={cancelled_in_fact}")
    unknown_products = int((~fact["product_id"].isin(products["product_id"])).sum())
    report.add("fact_sales.product_fk", unknown_products == 0, f"orphans={unknown_products}")
    unknown_customers = int((~fact["customer_id"].isin(customers["customer_id"])).sum())
    report.add("fact_sales.customer_fk", unknown_customers == 0, f"orphans={unknown_customers}")
    if "line_amount" in fact.columns:
        negatives = int((fact["line_amount"] < 0).sum())
        report.add("fact_sales.non_negative", negatives == 0, f"negatives={negatives}")
    return report


def format_report(report: QualityReport) -> str:
    status = "ok" if report.ok else "failed"
    lines = [f"quality {status}: {sum(g.ok for g in report.gates)}/{len(report.gates)} gates"]
    for gate in report.gates:
        mark = "PASS" if gate.ok else "FAIL"
        lines.append(f"  {mark} {gate.name} ({gate.detail})")
    return "\n".join(lines)
