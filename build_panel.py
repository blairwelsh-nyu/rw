"""
Build a balanced US state-month panel of ransomware attacks from ransomware.xlsx.

Attack counts are split into:
  - public sector  (Government, Healthcare, Education)
      n_govt, n_health, n_edu, n_public
  - private sector (Business)
      n_private
  - n_total

Sample period: Jan 2018 – Aug 2025 (full extent of the raw data).
Panel dimensions: 51 states (50 + DC) × 92 months = 4,692 rows.
"""

import pandas as pd
import itertools

# ── 1. Load ───────────────────────────────────────────────────────────────────
df = pd.read_excel("ransomware.xlsx")

# ── 2. Column cleanup ─────────────────────────────────────────────────────────
# Drop the duplicate ' Year' column (leading space)
df = df.drop(columns=[" Year"], errors="ignore")

# Normalise column names to snake_case
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
    .str.replace("-", "_", regex=False)
)
# Rename for clarity
df = df.rename(columns={"n_records": "records_affected"})

# ── 3. Fix known state encoding errors ────────────────────────────────────────
# 'New Dakota'      → 'North Dakota'  (Forum Communications, Fargo ND)
# 'California/Nevada' → 'Nevada'      (Washoe Tribe, Lake Tahoe)
# 'Texas, Arkansas'  → 'Texas'        (Texarkana Water Utility, TX side)
state_fixes = {
    "New Dakota": "North Dakota",
    "California/Nevada": "Nevada",
    "Texas, Arkansas": "Texas",
}
df["state_name"] = df["state_name"].replace(state_fixes)

# ── 4. Drop rows without a US state ──────────────────────────────────────────
df = df.dropna(subset=["state_name"])

# Keep only the 50 states + DC
us_states = {
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
    "Connecticut", "Delaware", "District of Columbia", "Florida", "Georgia",
    "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky",
    "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota",
    "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire",
    "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota",
    "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island",
    "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah", "Vermont",
    "Virginia", "Washington", "West Virginia", "Wisconsin", "Wyoming",
}
df = df[df["state_name"].isin(us_states)]

# ── 5. Fix known month encoding errors then enforce integer year/month ────────
# Row with Month="Janaury 2023" → Month_N=1 (typo of January)
df.loc[(df["year"] == 2023) & (df["month_n"].isna()) & (df["month"].str.contains("Jan", na=False)), "month_n"] = 1
# Drop rows where month_n is still NaN (year-only month values, unrecoverable)
df = df.dropna(subset=["month_n"])

df["year"] = df["year"].astype(int)
df["month"] = df["month_n"].astype(int)

# ── 6. Trim to sample period Jan 2018 – Aug 2025 ─────────────────────────────
df["ym"] = df["year"] * 100 + df["month"]
df = df[(df["ym"] >= 201801) & (df["ym"] <= 202508)]
df = df.drop(columns=["ym"])

# ── 7. Classify industry into public vs private ───────────────────────────────
# Public  → Government, Healthcare, Education
# Private → Business  (Manufacturing, Finance, Service, Technology, Retail, …)
industry_map = {
    "Government": "govt",
    "Healthcare": "health",
    "Education": "edu",
    "Business": "private",
}
df["sector"] = df["industry"].map(industry_map)

# Rows with unmapped industry (none expected, but guard anyway)
unmapped = df["sector"].isna().sum()
if unmapped:
    print(f"WARNING: {unmapped} rows have unmapped industry; treated as 'other' and excluded from sector counts.")

# ── 8. Aggregate to state-month counts ───────────────────────────────────────
agg = (
    df.groupby(["state_name", "year", "month", "sector"])
    .size()
    .reset_index(name="n")
)

# Pivot on sector
pivot = agg.pivot_table(
    index=["state_name", "year", "month"],
    columns="sector",
    values="n",
    aggfunc="sum",
    fill_value=0,
).reset_index()
pivot.columns.name = None

# Ensure all sector columns exist even if a sector never appears in a cell
for col in ["govt", "health", "edu", "private"]:
    if col not in pivot.columns:
        pivot[col] = 0

# Combined public count
pivot["n_public"] = pivot["govt"] + pivot["health"] + pivot["edu"]
pivot["n_total"] = pivot["n_public"] + pivot["private"]

# Rename for clarity
pivot = pivot.rename(
    columns={
        "govt": "n_govt",
        "health": "n_health",
        "edu": "n_edu",
        "private": "n_private",
    }
)

# ── 9. Build the balanced skeleton ───────────────────────────────────────────
# All state × year × month combinations within the sample window
months = [
    (y, m)
    for y in range(2018, 2026)
    for m in range(1, 13)
    if (y, m) <= (2025, 8)   # sample ends Aug 2025
]
skeleton = pd.DataFrame(
    [(s, y, m) for s, (y, m) in itertools.product(sorted(us_states), months)],
    columns=["state_name", "year", "month"],
)

# ── 10. Merge counts onto skeleton (zeros for empty cells) ───────────────────
panel = skeleton.merge(pivot, on=["state_name", "year", "month"], how="left")
count_cols = ["n_govt", "n_health", "n_edu", "n_private", "n_public", "n_total"]
panel[count_cols] = panel[count_cols].fillna(0).astype(int)

# ── 11. Add convenience columns ──────────────────────────────────────────────
panel["year_month"] = panel["year"].astype(str) + "-" + panel["month"].astype(str).str.zfill(2)
panel = panel.sort_values(["state_name", "year", "month"]).reset_index(drop=True)

# Reorder columns
panel = panel[["state_name", "year", "month", "year_month",
               "n_total", "n_public", "n_private",
               "n_govt", "n_health", "n_edu"]]

# ── 12. Save ─────────────────────────────────────────────────────────────────
panel.to_csv("ransomware_panel.csv", index=False)

# ── 13. Summary ──────────────────────────────────────────────────────────────
n_states = panel["state_name"].nunique()
n_periods = panel[["year", "month"]].drop_duplicates().shape[0]
print(f"Panel dimensions : {n_states} states × {n_periods} months = {len(panel):,} rows")
print(f"Sample period    : {panel['year_month'].min()} to {panel['year_month'].max()}")
print(f"Total attacks    : {panel['n_total'].sum():,}")
print(f"  Public sector  : {panel['n_public'].sum():,}  "
      f"(govt={panel['n_govt'].sum()}, health={panel['n_health'].sum()}, edu={panel['n_edu'].sum()})")
print(f"  Private sector : {panel['n_private'].sum():,}")
print(f"\nCells with ≥1 attack : {(panel['n_total'] > 0).sum():,} "
      f"({(panel['n_total'] > 0).mean():.1%} of panel)")
print(f"\nTop 10 states by total attacks:")
print(panel.groupby("state_name")["n_total"].sum().sort_values(ascending=False).head(10).to_string())
print(f"\nSaved → ransomware_panel.csv")
