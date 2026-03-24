import csv
import math

def parse_percent(value):
    if not value or value.strip() == '':
        return None
    cleaned = value.strip().rstrip('%')
    try:
        return float(cleaned)
    except ValueError:
        return None

rows = []
with open('tnc-survey-data.csv', newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        ground = parse_percent(row['Carpobrotus edulis cover'])
        predicted = parse_percent(row['Prediction cover'])
        if ground is not None and predicted is not None:
            rows.append({'id': row['Survey ID'].strip(), 'ground': ground, 'predicted': predicted})

buckets = [
    ("0%",        lambda g: g == 0),
    (">0–10%",    lambda g: 0 < g < 10),
    ("10–25%",    lambda g: 10 <= g <= 25),
    ("25–50%",    lambda g: 25 < g <= 50),
    (">50%",      lambda g: g > 50),
]

print(f"{'Bucket':>10}  {'N':>4}  {'MAE':>8}  {'RMSE':>8}  {'Mean error':>12}  Plots")
print("-" * 75)

for label, condition in buckets:

    # Find rows with field coverage within bucket
    subset = [r for r in rows if condition(r['ground'])]
    if not subset:    # Print statement if no data in bucket
        print(f"{label:>10}  {'0':>4}  {'N/A':>8}  {'N/A':>8}  {'N/A':>12}")
        continue


    errors = [r['predicted'] - r['ground'] for r in subset]  # Calculate difference in coverage from model and field for each row.
    abs_errors = [abs(e) for e in errors]
    mae  = sum(abs_errors) / len(abs_errors)   # Mean absolute error
    rmse = math.sqrt(sum(e**2 for e in errors) / len(errors))   # Root mean square error
    mean_err = sum(errors) / len(errors)  # Mean squared error: positive = model overestimates

    plot_ids = ", ".join(r['id'] for r in subset)
    print(f"{label:>10}  {len(subset):>4}  {mae:>7.1f}%  {rmse:>7.1f}%  {mean_err:>+11.1f}%  {plot_ids}")

print("\nMean error: positive = model overestimates, negative = model underestimates")
