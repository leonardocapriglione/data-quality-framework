"""Generate a small synthetic orders CSV with known data quality problems."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

rng = random.Random(1)
rows = []
base = datetime(2025, 12, 1)
for i in range(1, 201):
    rows.append(
        {
            "order_id": f"O{i:05d}",
            "customer_email": f"user{i}@example.com",
            "status": rng.choice(["completed", "completed", "cancelled", "pending"]),
            "amount": f"{rng.uniform(5, 300):.2f}",
            "created_at": (base + timedelta(hours=rng.randint(0, 24 * 30))).isoformat(sep=" "),
        }
    )

# Inject problems
rows[3]["order_id"] = ""                 # missing key
rows[10]["order_id"] = rows[11]["order_id"]  # duplicate key
rows[20]["amount"] = "-15.00"            # negative amount
rows[30]["amount"] = "abc"               # not numeric
rows[40]["status"] = "shipped??"         # unexpected status
rows[50]["customer_email"] = "not-an-email"

out = Path(__file__).parent / "orders_sample.csv"
with out.open("w", newline="", encoding="utf-8") as fh:
    writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print(f"wrote {out}")
