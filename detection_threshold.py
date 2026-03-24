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

def fmt(v): return f"{v:.1f}%" if v is not None else "N/A"

thresholds = range(0, 105, 5)

print("--- Ground coverage >= X% ---\n")
print(f"{'Threshold':>10}  {'Plots >= X':>10}  {'Sensitivity':>12}  {'Precision':>10}  {'F1':>8}  {'Detection rate':>15}")
print("-" * 72)

for x in thresholds:
    above      = [r for r in rows if r['ground'] >= x]
    pred_above = [r for r in rows if r['predicted'] >= x]
    tp         = [r for r in above if r['predicted'] >= x]

    n_above      = len(above)
    n_pred_above = len(pred_above)
    n_tp         = len(tp)

    sensitivity = (n_tp / n_above * 100) if n_above > 0 else None
    precision   = (n_tp / n_pred_above * 100) if n_pred_above > 0 else None
    f1          = (2 * sensitivity * precision / (sensitivity + precision)
                   if sensitivity and precision else None)
    det_rate    = (n_tp / n_above * 100) if n_above > 0 else None

    print(f"{x:>9}%  {n_above:>10}  {fmt(sensitivity):>12}  {fmt(precision):>10}  {fmt(f1):>8}  {fmt(det_rate):>15}")

print("\n--- Ground coverage <= X% ---\n")
print(f"{'Threshold':>10}  {'Plots <= X':>10}  {'Detected':>10}  {'Detection rate':>15}")
print("-" * 52)

for x in thresholds:
    below    = [r for r in rows if r['ground'] <= x]
    detected = [r for r in below if r['predicted'] <= x]
    n_below   = len(below)
    n_detected = len(detected)
    rate = (n_detected / n_below * 100) if n_below > 0 else None
    print(f"{x:>9}%  {n_below:>10}  {n_detected:>10}  {fmt(rate):>15}")
