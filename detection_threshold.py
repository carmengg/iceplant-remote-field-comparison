import csv

def parse_percent(value):
    """Parse a percentage value like '3%', '23.07%', or '0' into a float (0-100)."""
    if not value or value.strip() == '':
        return None
    cleaned = value.strip().rstrip('%')
    try:
        return float(cleaned)
    except ValueError:
        return None

# Load data
rows = []
with open('tnc-survey-data.csv', newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        ground = parse_percent(row['Carpobrotus edulis cover'])
        predicted = parse_percent(row['Prediction cover'])
        if ground is not None and predicted is not None:
            rows.append({
                'id': row['Survey ID'].strip(),
                'ground': ground,
                'predicted': predicted,
            })

print(f"Loaded {len(rows)} plots with valid ground and prediction values.\n")

# For each threshold, count plots where ground >= threshold and model detected (predicted >= threshold)
thresholds = range(0, 105, 5)

print(f"{'Threshold':>10}  {'Plots >= X':>10}  {'Detected':>10}  {'Detection rate':>15}")
print("-" * 52)

for x in thresholds:
    above = [r for r in rows if r['ground'] >= x]
    detected = [r for r in above if r['predicted'] >= x]
    n_above = len(above)
    n_detected = len(detected)
    rate = (n_detected / n_above * 100) if n_above > 0 else float('nan')
    rate_str = f"{rate:.1f}%" if n_above > 0 else "N/A"
    print(f"{x:>9}%  {n_above:>10}  {n_detected:>10}  {rate_str:>15}")
