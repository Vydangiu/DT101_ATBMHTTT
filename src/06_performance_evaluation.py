
from pathlib import Path
import subprocess
import sys
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
PROTECTED = BASE / "data/protected"

RUNS = 3
results = []

# Run experiments
for run in range(1, RUNS + 1):

    print(f"\n===== RUN {run}/{RUNS} =====")

    subprocess.run(
        [
            sys.executable,
            str(BASE / "src/03_pseudonymization.py")
        ],
        check=True,
        cwd=BASE
    )

    summary = pd.read_csv(
        BASE / "results/pseudonymization_summary.csv"
    )

    for _, row in summary.iterrows():

        method = row["method"]

        size = (
            PROTECTED / f"{method}.csv"
        ).stat().st_size

        # Include encrypted vault and key for M3
        if method == "M3_proposed":
            size += (
                PROTECTED / "identity_vault.enc"
            ).stat().st_size

            size += (
                BASE / "private/vault.key"
            ).stat().st_size

        results.append({
            "run": run,
            "method": method,
            "records": row["records"],
            "execution_time": row["execution_time"],
            "storage_bytes": size,
            "throughput": (
                row["records"] /
                row["execution_time"]
            )
        })

# Save all runs
df = pd.DataFrame(results)

df.to_csv(
    BASE / "results/performance_runs.csv",
    index=False
)

# Aggregate results
summary = df.groupby(
    "method", sort=False
).agg(
    mean_time=("execution_time", "mean"),
    std_time=("execution_time", "std"),
    mean_throughput=("throughput", "mean"),
    storage_bytes=("storage_bytes", "mean")
).reset_index()

summary["storage_mb"] = (
    summary["storage_bytes"] / 1024**2
)

baseline_size = summary.loc[
    summary["method"] == "M0_baseline",
    "storage_bytes"
].iloc[0]

summary["storage_overhead_percent"] = (
    (summary["storage_bytes"] - baseline_size)
    / baseline_size * 100
)

summary.to_csv(
    BASE / "results/performance_summary.csv",
    index=False
)

print("\n===== PERFORMANCE SUMMARY =====")
print(summary.round(4).to_string(index=False))

labels = ["M0", "M1", "M2", "M3"]

# Chart 1: Execution time
fig, ax = plt.subplots(figsize=(9, 5))

bars = ax.bar(
    labels,
    summary["mean_time"],
    yerr=summary["std_time"],
    capsize=5
)

ax.bar_label(bars, fmt="%.4f", padding=10)
ax.set_ylim(0, (
    summary["mean_time"] + summary["std_time"]
).max() * 1.3)

ax.set_ylabel("Execution Time (seconds)")
ax.set_title("Average Execution Time (3 Runs)")

plt.tight_layout()
plt.savefig(
    BASE / "figures/06_execution_time.png",
    dpi=300
)
plt.close()

# Chart 2: Storage
fig, ax = plt.subplots(figsize=(9, 5))

bars = ax.bar(
    labels,
    summary["storage_mb"]
)

ax.bar_label(bars, fmt="%.2f", padding=5)
ax.set_ylim(0, summary["storage_mb"].max() * 1.2)
ax.set_ylabel("Storage (MiB)")
ax.set_title("Storage Cost Comparison")

plt.tight_layout()
plt.savefig(
    BASE / "figures/07_storage_comparison.png",
    dpi=300
)
plt.close()

# Chart 3: Stability across runs
fig, ax = plt.subplots(figsize=(9, 5))

for method, label in zip(
    summary["method"], labels
):
    subset = df[df["method"] == method]

    ax.plot(
        subset["run"],
        subset["execution_time"],
        marker="o",
        label=label
    )

ax.set_xticks([1, 2, 3])
ax.set_xlabel("Run")
ax.set_ylabel("Execution Time (seconds)")
ax.set_title("Performance Stability Across Runs")
ax.legend()

plt.tight_layout()
plt.savefig(
    BASE / "figures/08_stability.png",
    dpi=300
)
plt.close()

print("\nPERFORMANCE EVALUATION COMPLETED")

