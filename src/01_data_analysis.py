
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "incident_event_log.csv"
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"

RESULTS_DIR.mkdir(exist_ok=True)
FIGURES_DIR.mkdir(exist_ok=True)

# 1. Load dataset
df = pd.read_csv(DATA_PATH, na_values=["?"])

print("=" * 60)
print("DT101 - DATA ANALYSIS")
print("=" * 60)

# 2. Dataset overview
print("\n[1] DATASET OVERVIEW")
print("Total records:", len(df))
print("Total features:", df.shape[1])
print("Unique incidents:", df["number"].nunique())
print("Unique opened_by:", df["opened_by"].nunique())
print("Unique caller_id:", df["caller_id"].nunique())
print("Duplicated rows:", df.duplicated().sum())

# 3. Data attributes
print("\n[2] DATA ATTRIBUTES")
print(df.dtypes.to_string())

# 4. Missing values
missing = pd.DataFrame({
    "missing_count": df.isna().sum(),
    "missing_percent": df.isna().mean() * 100
})

missing = missing.sort_values(
    "missing_count", ascending=False
)

print("\n[3] MISSING VALUES")
print(missing.to_string())

missing.to_csv(RESULTS_DIR / "missing_values.csv")

# 5. Select first event for each incident
incidents = df.drop_duplicates(
    subset="number", keep="first"
).copy()

print("\n[4] INCIDENT-LEVEL DATA")
print("Total incidents:", len(incidents))

# 6. Reporting channels
channels = incidents["contact_type"].value_counts()

print("\n[5] REPORTING CHANNELS")
print(channels.to_string())

channels.to_csv(RESULTS_DIR / "reporting_channels.csv")

plt.figure(figsize=(10, 6))
channels.plot(kind="bar")
plt.title("Incident Reporting Channels")
plt.xlabel("Contact Type")
plt.ylabel("Number of Incidents")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig(
    FIGURES_DIR / "01_reporting_channels.png",
    dpi=300
)
plt.close()

# 7. Incident priority
priority = incidents["priority"].value_counts()

print("\n[6] INCIDENT PRIORITY")
print(priority.to_string())

priority.to_csv(RESULTS_DIR / "incident_priority.csv")

plt.figure(figsize=(10, 6))
priority.plot(kind="bar")
plt.title("Incident Priority Distribution")
plt.xlabel("Priority")
plt.ylabel("Number of Incidents")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig(
    FIGURES_DIR / "02_incident_priority.png",
    dpi=300
)
plt.close()

# 8. Incidents per caller
caller_counts = incidents["caller_id"].value_counts()

print("\n[7] IDENTITY LINKABILITY")
print("Unique callers:", len(caller_counts))
print("Callers with multiple incidents:",
      (caller_counts > 1).sum())
print("Maximum incidents per caller:",
      caller_counts.max())

plt.figure(figsize=(10, 6))
plt.hist(caller_counts, bins=40)
plt.yscale("log")
plt.title("Distribution of Incidents per Caller")
plt.xlabel("Number of Incidents")
plt.ylabel("Number of Callers (log scale)")
plt.tight_layout()
plt.savefig(
    FIGURES_DIR / "03_caller_distribution.png",
    dpi=300
)
plt.close()

# 9. Save summary
summary = pd.DataFrame({
    "metric": [
        "Total records",
        "Total features",
        "Unique incidents",
        "Unique opened_by",
        "Unique caller_id",
        "Duplicated rows"
    ],
    "value": [
        len(df),
        df.shape[1],
        df["number"].nunique(),
        df["opened_by"].nunique(),
        df["caller_id"].nunique(),
        df.duplicated().sum()
    ]
})

summary.to_csv(
    RESULTS_DIR / "dataset_summary.csv",
    index=False
)

print("\n" + "=" * 60)
print("DATA ANALYSIS COMPLETED")
print("Results:", RESULTS_DIR)
print("Figures:", FIGURES_DIR)
print("=" * 60)

