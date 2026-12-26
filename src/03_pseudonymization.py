
from pathlib import Path
import pandas as pd
import secrets
import json
import os
import time
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

BASE = Path(__file__).resolve().parents[1]
OUTPUT = BASE / "data" / "protected"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(BASE / "data/incidents_clean.csv")

IDENTITY = ["caller_id", "opened_by"]
results = []

def generate_token():
    return secrets.token_hex(16)

def save_dataset(data, name, start):
    data.to_csv(OUTPUT / f"{name}.csv", index=False)

    elapsed = time.perf_counter() - start

    results.append({
        "method": name,
        "records": len(data),
        "execution_time": elapsed
    })

    print(f"{name}: {len(data)} records")
    print(f"Execution time: {elapsed:.6f} seconds")

# M0: Original dataset
start = time.perf_counter()

m0 = df.copy()

save_dataset(m0, "M0_baseline", start)

# M1: Fixed token per identity
start = time.perf_counter()

m1 = df.copy()

for col in IDENTITY:
    mapping = {
        value: generate_token()
        for value in df[col].unique()
    }

    m1[col] = df[col].map(mapping)

save_dataset(m1, "M1_fixed_token", start)

# M2: Unique token per incident
start = time.perf_counter()

m2 = df.copy()

for col in IDENTITY:
    m2[col] = [
        generate_token() for _ in range(len(df))
    ]

save_dataset(m2, "M2_incident_token", start)

# M3: Proposed method
start = time.perf_counter()

m3 = df.copy()

vault = {}

# Generate tokens and preserve identity mapping
for col in IDENTITY:
    tokens = []

    for value in df[col]:
        token = generate_token()

        vault[token] = {
            "field": col,
            "original_id": str(value)
        }

        tokens.append(token)

    m3[col] = tokens

# Generalize timestamp to month
m3["opened_at"] = pd.to_datetime(
    m3["opened_at"]
).dt.strftime("%Y-%m")

# Suppress location information
m3["location"] = "Suppressed"

# Remove original incident identifiers
m3["number"] = [
    generate_token() for _ in range(len(df))
]

# Encrypt identity vault using AES-256-GCM
key = AESGCM.generate_key(bit_length=256)
aes = AESGCM(key)

nonce = os.urandom(12)

plaintext = json.dumps(vault).encode()

ciphertext = aes.encrypt(
    nonce, plaintext, None
)

vault_path = OUTPUT / "identity_vault.enc"

vault_path.write_bytes(nonce + ciphertext)

# Save experimental key separately
key_dir = BASE / "private"
key_dir.mkdir(exist_ok=True, mode=0o700)

key_path = key_dir / "vault.key"
key_path.write_bytes(key)
key_path.chmod(0o600)

save_dataset(m3, "M3_proposed", start)

# Save preliminary results
summary = pd.DataFrame(results)

summary.to_csv(
    BASE / "results/pseudonymization_summary.csv",
    index=False
)

print("\n===== PSEUDONYMIZATION COMPLETED =====")
print(summary.to_string(index=False))

print("\nIdentity Vault entries:", len(vault))
print("Encryption: AES-256-GCM")
print("Output:", OUTPUT)

