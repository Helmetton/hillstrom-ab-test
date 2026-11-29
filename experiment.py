from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from math import sqrt
from pathlib import Path

import duckdb
from scipy.stats import t


ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "data" / "hillstrom.csv"
SEGMENTS = {"A": "No E-Mail", "B": "Mens E-Mail", "C": "Womens E-Mail"}
COMPARISONS = {
    "Mens vs No Email": ("B", "A"),
    "Womens vs No Email": ("C", "A"),
    "Mens vs Womens": ("B", "C"),
}


@dataclass(frozen=True)
class Group:
    n_customers: int
    n_visitors: int
    n_buyers: int
    total_spend: Decimal
    sum_spend_sq: Decimal

    @property
    def visit_rate(self):
        return self.n_visitors / self.n_customers

    @property
    def conversion_rate(self):
        return self.n_buyers / self.n_customers

    @property
    def spend_per_customer(self):
        return Fraction(self.total_spend) / self.n_customers


@dataclass(frozen=True)
class Estimate:
    point: float
    low: float
    high: float


def load_groups(csv_path: Path = CSV_PATH):
    if not csv_path.is_file():
        raise FileNotFoundError(csv_path)

    query = (ROOT / "analysis.sql").read_text(encoding="utf-8")
    with duckdb.connect() as connection:
        rows = connection.execute(query, [str(csv_path)]).fetchall()

    by_segment = {}
    for segment, n, visitors, buyers, total, sum_sq, invalid in rows:
        if invalid:
            raise ValueError(f"{segment} contains {invalid:,} invalid outcome rows.")
        by_segment[segment] = Group(n, visitors, buyers, total, sum_sq)

    missing = set(SEGMENTS.values()) - by_segment.keys()
    if missing:
        raise ValueError(f"Missing experiment groups: {', '.join(sorted(missing))}.")
    return {arm: by_segment[segment] for arm, segment in SEGMENTS.items()}


def compare_proportions(count, n, baseline_count, baseline_n):
    proportion, baseline = count / n, baseline_count / baseline_n
    point = proportion - baseline
    se = sqrt(proportion * (1 - proportion) / n + baseline * (1 - baseline) / baseline_n)
    margin = 1.96 * se
    return Estimate(point, point - margin, point + margin)


def spend_mean_variance(group):
    n = group.n_customers
    variance = (Fraction(group.sum_spend_sq) - Fraction(group.total_spend) ** 2 / n) / (n - 1)
    return variance / n


def compare_spend(group, baseline):
    v = spend_mean_variance(group)
    v_baseline = spend_mean_variance(baseline)
    se = sqrt(v + v_baseline)
    df = float(
        (v + v_baseline) ** 2
        / (v**2 / (group.n_customers - 1) + v_baseline**2 / (baseline.n_customers - 1))
    )
    point = float(group.spend_per_customer - baseline.spend_per_customer)
    margin = t.ppf(0.975, df) * se
    return Estimate(point, point - margin, point + margin)


def compare(group, baseline):
    n, baseline_n = group.n_customers, baseline.n_customers
    return {
        "visit": compare_proportions(group.n_visitors, n, baseline.n_visitors, baseline_n),
        "conversion": compare_proportions(group.n_buyers, n, baseline.n_buyers, baseline_n),
        "spend": compare_spend(group, baseline),
    }
