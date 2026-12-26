
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    BASE / "data/incident_event_log.csv",
    na_values=["?"]
)

print("Ban ghi ban dau:", len(df))

# Chon cac thuoc tinh can thiet
columns = [
    "number", "caller_id", "opened_by",
    "opened_at", "location", "contact_type",
    "category", "subcategory", "impact",
    "urgency", "priority", "sys_updated_at"
]

df = df[columns].copy()

# Chuan hoa thoi gian
for col in ["opened_at", "sys_updated_at"]:
    df[col] = pd.to_datetime(
        df[col], dayfirst=True, errors="coerce"
    )

# Lay ban ghi som nhat cua moi su co
df = df.sort_values("sys_updated_at")
df = df.drop_duplicates("number", keep="first")

print("So su co rieng biet:", len(df))

# Loai ban ghi thieu thong tin dinh danh
df = df.dropna(
    subset=["caller_id", "opened_by", "opened_at"]
)

# Xu ly gia tri thieu cua thuoc tinh phan loai
categorical = [
    "location", "contact_type", "category",
    "subcategory", "impact", "urgency", "priority"
]

df[categorical] = df[categorical].fillna("Unknown")

df = df.drop(columns=["sys_updated_at"])
df = df.reset_index(drop=True)

# Luu du lieu sau tien xu ly
df.to_csv(
    BASE / "data/incidents_clean.csv",
    index=False
)

print("\n===== PREPROCESSING RESULTS =====")
print("Total incidents:", len(df))
print("Total features:", df.shape[1])
print("Unique callers:", df["caller_id"].nunique())
print("Unique opened_by:", df["opened_by"].nunique())
print("Missing values:", df.isna().sum().sum())
print("Duplicated incidents:", df["number"].duplicated().sum())
print("Saved: data/incidents_clean.csv")




