from html import escape

import duckdb
import plotly.graph_objects as go
import streamlit as st

from experiment import COMPARISONS, ROOT, SEGMENTS, compare, load_groups


METRICS = {
    "visit": ("Website visits", "Visit rate", "Visitors", 2),
    "conversion": ("Purchase conversion", "Purchase conversion", "Buyers", 3),
    "spend": ("Spend per customer", "Spend per customer", "Customer spend", 2),
}
DEFAULT_COMPARISON = "Mens vs Womens"
ACCENT = "#087F73"


def money(value, decimals=2):
    sign = "−" if value < 0 else ""
    return f"{sign}${abs(value):,.{decimals}f}"


def signed_money(value, decimals=2):
    return ("+" if value > 0 else "") + money(value, decimals)


def absolute_label(metric, value):
    if metric == "spend":
        return money(float(value))
    return f"{value:.{METRICS[metric][3]}%}"


def effect_label(metric, value):
    if metric == "spend":
        return signed_money(value)
    return f"{100 * value:+.{METRICS[metric][3]}f} pp".replace("-", "−")


def overview(groups):
    headers = "".join(
        f'<th scope="col" class="arm-{arm}"><span class="arm-dot"></span>'
        f'{escape(SEGMENTS[arm])}<small>{group.n_customers:,} customers</small></th>'
        for arm, group in groups.items()
    )
    rows = []
    for metric, values in (
        ("visit", [group.visit_rate for group in groups.values()]),
        ("conversion", [group.conversion_rate for group in groups.values()]),
        ("spend", [group.spend_per_customer for group in groups.values()]),
    ):
        maximum = max(values)
        cells = "".join(
            f'<td class="arm-{arm}"><span class="overview-value">{absolute_label(metric, value)}</span>'
            f'<div class="bar-track" aria-hidden="true">'
            f'<div class="bar-fill" style="width: {100 * float(value / maximum) if maximum else 0:.3f}%">'
            '</div></div></td>'
            for arm, value in zip(groups, values)
        )
        rows.append(f'<tr><th scope="row">{METRICS[metric][1]}</th>{cells}</tr>')
    return (
        '<div class="overview" tabindex="0" role="region" aria-label="Experiment overview">'
        '<table class="overview-table">'
        f'<thead><tr><th scope="col">Metric</th>{headers}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def interval_chart(metric, estimate, domain):
    multiplier = 1 if metric == "spend" else 100
    axis_low, axis_high = (bound * multiplier for bound in domain)
    point = estimate.point * multiplier
    chart = go.Figure(
        go.Scatter(
            x=[point],
            y=[0],
            mode="markers",
            marker={"color": ACCENT, "size": 11, "line": {"color": "#FFFFFF", "width": 1.5}},
            error_x={
                "type": "data",
                "symmetric": False,
                "array": [(estimate.high - estimate.point) * multiplier],
                "arrayminus": [(estimate.point - estimate.low) * multiplier],
                "color": ACCENT,
                "thickness": 3,
                "width": 6,
            },
            hovertemplate=(
                f"{effect_label(metric, estimate.point)}<br>95% CI: "
                f"{effect_label(metric, estimate.low)} to {effect_label(metric, estimate.high)}"
                "<extra></extra>"
            ),
        )
    )
    chart.add_vline(x=0, line_color="#667B91", line_dash="dot", line_width=1.5)
    chart.update_xaxes(
        range=[axis_low, axis_high],
        title_text="USD per customer" if metric == "spend" else "Percentage points",
        title_font={"size": 11, "color": "#486078"},
        tickfont={"size": 11, "color": "#486078"},
        nticks=5,
        ticks="outside",
        ticklen=3,
        ticksuffix="",
        showgrid=False,
        zeroline=False,
        fixedrange=True,
        showline=True,
        linecolor="#D9E2EC",
    )
    chart.update_yaxes(visible=False, range=[-1, 1], fixedrange=True)
    chart.update_layout(
        template="none",
        height=112,
        margin={"l": 12, "r": 14, "t": 4, "b": 44},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        hoverlabel={"bgcolor": "#13223B", "font_color": "#FFFFFF"},
    )
    return chart


def impact_panel(first, second, effects):
    spend = effects["spend"]
    left, right = escape(SEGMENTS[first]), escape(SEGMENTS[second])
    if spend.low > 0:
        conclusion = f"The spending estimate favors {left} over {right} over two weeks."
    elif spend.high < 0:
        conclusion = f"The spending estimate favors {right} over {left} over two weeks."
    else:
        conclusion = f"The spending difference between {left} and {right} remains uncertain."

    counts = "".join(
        f'<div class="impact-cell"><span>{METRICS[metric][2]}</span>'
        f'<strong>{1000 * effects[metric].point:+,.0f}</strong></div>'
        for metric in ("visit", "conversion")
    )
    return (
        '<section class="impact" aria-labelledby="impact-title">'
        '<div class="impact-copy"><h2 id="impact-title">Impact per 1,000 customers</h2>'
        f'<p>{conclusion}</p></div><div class="impact-values">{counts}'
        '<div class="impact-cell impact-spend"><span>Customer spend</span>'
        f'<strong>{signed_money(spend.point * 1000, 0)}</strong>'
        f'<small>95% CI {money(spend.low * 1000, 0)} to {money(spend.high * 1000, 0)}</small>'
        '</div></div></section>'
    )


st.set_page_config(page_title="Hillstrom Email Experiment", layout="wide")
st.html(ROOT / "dashboard.css")

try:
    groups = load_groups()
except FileNotFoundError:
    st.error("The dataset is missing. Follow the download steps in data_source.md.")
    st.stop()
except (ValueError, duckdb.Error) as error:
    st.error(f"The experiment data could not be loaded. {error}")
    st.stop()

all_effects = {
    name: compare(groups[first], groups[second])
    for name, (first, second) in COMPARISONS.items()
}
total_customers = sum(group.n_customers for group in groups.values())

st.title("Hillstrom Email Experiment", anchor=False)
st.html(
    '<div class="experiment-meta"><span><strong>2 weeks</strong> of observation</span>'
    f'<span><strong>{total_customers:,}</strong> customers</span></div>'
)

st.header("Experiment overview", anchor=False)
st.html(overview(groups))

st.header("Campaign comparison", anchor=False)
options = tuple(COMPARISONS)
selection = st.radio(
    "Select a campaign comparison",
    options,
    index=options.index(DEFAULT_COMPARISON),
    horizontal=True,
    key="comparison",
    label_visibility="collapsed",
)
first, second = COMPARISONS[selection]
effects = all_effects[selection]
st.caption(f"{SEGMENTS[first]} minus {SEGMENTS[second]}. Dotted lines mark zero difference.")

for column, (metric, estimate) in zip(st.columns(3, gap="small"), effects.items()):
    points = [comparison[metric] for comparison in all_effects.values()]
    left = min(0, *(point.low for point in points))
    right = max(0, *(point.high for point in points))
    padding = 0.13 * (right - left) or 0.01
    with column, st.container(border=True, key=f"effect-{metric}"):
        st.html(
            f'<div class="effect-card"><h3>{METRICS[metric][0]}</h3>'
            f'<strong class="effect-point">{effect_label(metric, estimate.point)}</strong>'
            f'<span class="effect-ci">95% CI {effect_label(metric, estimate.low)} '
            f'to {effect_label(metric, estimate.high)}</span></div>'
        )
        st.plotly_chart(
            interval_chart(metric, estimate, (left - padding, right + padding)),
            key=f"interval_{metric}",
            theme=None,
            config={"displayModeBar": False, "responsive": True},
        )

st.html(impact_panel(first, second, effects))
st.caption(
    "Source: Hillstrom Email Analytics Challenge · Visit and purchase rates use all assigned customers. "
    "Spend includes customers with zero spend. Intervals use separate proportions or Welch’s method."
)
