
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
PROTECTED = BASE / "data/protected"

methods = [
    "M0_baseline",
    "M1_fixed_token",
    "M2_incident_token",
    "M3_proposed"
]

identity_fields = ["caller_id", "opened_by"]

quasi_identifiers = [
    "opened_at",
    "location",
    "contact_type",
    "category",
    "subcategory",
    "impact",
    "urgency",
    "priority"
]

results = []

for method in methods:

    df = pd.read_csv(PROTECTED / f"{method}.csv")

    n = len(df)

    direct_risks = []

    for col in identity_fields:

        counts = df[col].map(df[col].value_counts())

        risk = (counts > 1).mean() * 100

        direct_risks.append(risk)

    direct_risk = sum(direct_risks) / len(direct_risks)

    # Kich thuoc nhom co cung thuoc tinh gian tiep
    group_sizes = df.groupby(
        quasi_identifiers,
        dropna=False
    )["number"].transform("size")

    # Ty le ban ghi duy nhat
    uniqueness = (group_sizes == 1).mean() * 100

    # Rui ro nhan dien theo mo hinh 1/k
    indirect_risk = (1 / group_sizes).mean() * 100

    results.append({
        "method": method,
        "records": n,
        "direct_linkability_percent": direct_risk,
        "unique_records_percent": uniqueness,
        "indirect_risk_percent": indirect_risk,
        "average_group_size": group_sizes.mean()
    })

summary = pd.DataFrame(results)

summary.to_csv(
    BASE / "results/linkability_results.csv",
    index=False
)

print("\n===== LINKABILITY EVALUATION =====")
print(summary.round(4).to_string(index=False))

# Draw comparison chart
labels = ["M0", "M1", "M2", "M3"]

fig, ax = plt.subplots(figsize=(10, 6))

x = range(len(labels))

ax.bar(
    [i - 0.18 for i in x],
    summary["direct_linkability_percent"],
    width=0.36,
    label="Direct Linkability",
    color="#64748b"
)

ax.bar(
    [i + 0.18 for i in x],
    summary["indirect_risk_percent"],
    width=0.36,
    label="Indirect Risk (1/k)",
    color="#0d9488"
)

ax.set_xticks(list(x))
ax.set_xticklabels(labels)
ax.set_ylabel("Risk (%)")
ax.set_title("Linkability Risk Comparison")
ax.legend()
ax.set_ylim(0, 110)

plt.tight_layout()

plt.savefig(
    BASE / "figures/04_linkability_comparison.png",
    dpi=300
)

plt.close()

print("\nSaved: results/linkability_results.csv")
print("Saved: figures/04_linkability_comparison.png")

