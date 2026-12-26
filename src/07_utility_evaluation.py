
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]

original = pd.read_csv(
    BASE / "data/incidents_clean.csv"
)

methods = [
    "M0_baseline",
    "M1_fixed_token",
    "M2_incident_token",
    "M3_proposed"
]

attributes = [
    "category",
    "subcategory",
    "contact_type",
    "impact",
    "urgency",
    "priority",
    "location",
    "opened_at"
]

results = []
details = []

def distribution_similarity(a, b):

    p = a.value_counts(
        normalize=True, dropna=False
    )

    q = b.value_counts(
        normalize=True, dropna=False
    )

    p, q = p.align(q, fill_value=0)

    tvd = 0.5 * (p - q).abs().sum()

    return (1 - tvd) * 100

for method in methods:

    df = pd.read_csv(
        BASE / f"data/protected/{method}.csv"
    )

    scores = {}

    for col in attributes:

        scores[col] = distribution_similarity(
            original[col], df[col]
        )

        details.append({
            "method": method,
            "attribute": col,
            "utility_percent": scores[col]
        })

    core_attributes = [
        "category", "subcategory",
        "contact_type", "impact",
        "urgency", "priority"
    ]

    core_utility = sum(
        scores[c] for c in core_attributes
    ) / len(core_attributes)

    overall_utility = (
        sum(scores.values()) / len(scores)
    )

    # Evaluate monthly time statistics
    original_month = pd.to_datetime(
        original["opened_at"],
        format="mixed"
    ).dt.strftime("%Y-%m")

    protected_month = pd.to_datetime(
        df["opened_at"],
        format="mixed"
    ).dt.strftime("%Y-%m")

    monthly_utility = distribution_similarity(
        original_month, protected_month
    )

    results.append({
        "method": method,
        "record_retention_percent":
            len(df) / len(original) * 100,
        "core_utility_percent": core_utility,
        "overall_utility_percent": overall_utility,
        "monthly_utility_percent": monthly_utility
    })

summary = pd.DataFrame(results)
detail_df = pd.DataFrame(details)

summary.to_csv(
    BASE / "results/utility_summary.csv",
    index=False
)

detail_df.to_csv(
    BASE / "results/utility_details.csv",
    index=False
)

print("\n===== DATA UTILITY SUMMARY =====")
print(summary.round(4).to_string(index=False))

print("\n===== M3 ATTRIBUTE UTILITY =====")
print(
    detail_df[
        detail_df["method"] == "M3_proposed"
    ].round(4).to_string(index=False)
)

# Draw comparison chart
labels = ["M0", "M1", "M2", "M3"]
x = range(len(labels))

fig, ax = plt.subplots(figsize=(10, 6))

bars1 = ax.bar(
    [i - 0.18 for i in x],
    summary["core_utility_percent"],
    width=0.36,
    label="Core Data Utility",
    color="#0d9488"
)

bars2 = ax.bar(
    [i + 0.18 for i in x],
    summary["overall_utility_percent"],
    width=0.36,
    label="Overall Data Utility",
    color="#64748b"
)

ax.bar_label(bars1, fmt="%.1f%%", padding=4)
ax.bar_label(bars2, fmt="%.1f%%", padding=4)

ax.set_xticks(list(x))
ax.set_xticklabels(labels)
ax.set_ylim(0, 115)
ax.set_ylabel("Data Utility (%)")
ax.set_title("Data Utility Comparison")
ax.legend()

plt.tight_layout()

plt.savefig(
    BASE / "figures/09_data_utility.png",
    dpi=300
)

plt.close()

print("\nDATA UTILITY EVALUATION COMPLETED")

