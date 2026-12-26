
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import matplotlib.pyplot as plt
import json
import time

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

BASE = Path(__file__).resolve().parents[1]

original = pd.read_csv(
    BASE / "data/incidents_clean.csv"
)

protected = pd.read_csv(
    BASE / "data/protected/M3_proposed.csv"
)

key = (BASE / "private/vault.key").read_bytes()

encrypted = (
    BASE / "data/protected/identity_vault.enc"
).read_bytes()

nonce = encrypted[:12]
ciphertext = encrypted[12:]

audit_logs = []

# Giai ma Identity Vault
def decrypt_vault(decryption_key, data):

    aes = AESGCM(decryption_key)

    plaintext = aes.decrypt(
        nonce, data, None
    )

    return json.loads(plaintext)

# Mo phong phan quyen RBAC
def recover_identity(role, token, vault):

    allowed = role == "PrivacyOfficer"

    if not allowed:
        status = "DENIED"
        result = None
    elif token not in vault:
        status = "NOT_FOUND"
        result = None
    else:
        status = "SUCCESS"
        result = vault[token]["original_id"]

    audit_logs.append({
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "role": role,
        "token": token,
        "action": "RECOVER_IDENTITY",
        "status": status
    })

    return result

# 1. Authorized Recovery
start = time.perf_counter()

vault = decrypt_vault(key, ciphertext)

total = 0
success = 0

for col in ["caller_id", "opened_by"]:

    for token, original_id in zip(
        protected[col], original[col]
    ):

        recovered = recover_identity(
            "PrivacyOfficer",
            token,
            vault
        )

        total += 1

        if recovered == str(original_id):
            success += 1

recovery_time = time.perf_counter() - start

authorized_rate = success / total * 100

# 2. Unauthorized Recovery
unauthorized_attempts = 0
unauthorized_success = 0

roles = [
    "SecurityAnalyst",
    "Reporter",
    "Administrator"
]

for role in roles:

    for token in protected["caller_id"]:

        recovered = recover_identity(
            role, token, vault
        )

        unauthorized_attempts += 1

        if recovered is not None:
            unauthorized_success += 1

unauthorized_rate = (
    unauthorized_success /
    unauthorized_attempts * 100
)

# 3. Wrong encryption key
wrong_key_blocked = False

try:
    wrong_key = AESGCM.generate_key(
        bit_length=256
    )

    decrypt_vault(wrong_key, ciphertext)

except InvalidTag:
    wrong_key_blocked = True

# 4. Ciphertext tampering
tampering_detected = False

modified = bytearray(ciphertext)
modified[0] ^= 1

try:
    decrypt_vault(key, bytes(modified))

except InvalidTag:
    tampering_detected = True

# 5. Invalid token
invalid_token_blocked = (
    recover_identity(
        "PrivacyOfficer",
        "INVALID_TOKEN",
        vault
    ) is None
)

# 6. Save audit logs
audit_df = pd.DataFrame(audit_logs)

audit_df.to_csv(
    BASE / "results/recovery_audit_log.csv",
    index=False
)

# 7. Summary
summary = pd.DataFrame([
    {
        "metric": "Authorized Recovery",
        "attempts": total,
        "successful_recoveries": success,
        "rate_percent": authorized_rate
    },
    {
        "metric": "Unauthorized Recovery",
        "attempts": unauthorized_attempts,
        "successful_recoveries": unauthorized_success,
        "rate_percent": unauthorized_rate
    }
])

summary.to_csv(
    BASE / "results/recovery_results.csv",
    index=False
)

security_tests = pd.DataFrame({
    "test": [
        "Wrong encryption key blocked",
        "Ciphertext tampering detected",
        "Invalid token blocked"
    ],
    "passed": [
        wrong_key_blocked,
        tampering_detected,
        invalid_token_blocked
    ]
})

security_tests.to_csv(
    BASE / "results/security_tests.csv",
    index=False
)

print("\n===== RECOVERY EVALUATION =====")
print(summary.to_string(index=False))

print("\n===== SECURITY TESTS =====")
print(security_tests.to_string(index=False))

print("\nRecovery time:",
      round(recovery_time, 6), "seconds")

print("Audit records:", len(audit_df))

# 8. Draw recovery chart
labels = [
    "Authorized",
    "Unauthorized"
]

values = [
    authorized_rate,
    unauthorized_rate
]

fig, ax = plt.subplots(figsize=(8, 5))

bars = ax.bar(
    labels,
    values,
    color=["#0d9488", "#dc2626"],
    width=0.5
)

ax.bar_label(bars, fmt="%.2f%%", padding=5)

ax.set_ylim(0, 115)
ax.set_ylabel("Successful Recovery (%)")
ax.set_title("Identity Recovery Evaluation")

plt.tight_layout()

plt.savefig(
    BASE / "figures/05_recovery_comparison.png",
    dpi=300
)

plt.close()

print("\nRECOVERY EVALUATION COMPLETED")

