"""Turn the committed analysis exports into small CSVs for the Power BI dashboard.
Run from the repo root: python powerbi/prepare.py  ->  powerbi/data/*.csv
"""
import csv, json, os

OUT = "powerbi/data"
os.makedirs(OUT, exist_ok=True)
ev = json.load(open("analysis/export/evidence.json"))
cap = json.load(open("analysis/export/comparison.json"))["captured"]
m0 = json.load(open("analysis/m0_results.json"))


def write(name, header, rows):
    with open(f"{OUT}/{name}", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


# 1. Patients caught in the top 200, by method (held-out test set).
K = 199
write("top200.csv", ["method", "method_order", "caught"], [
    ["Random pick", 1, round(cap["random"][K], 1)],
    ["Age band", 2, round(cap["age"][K], 1)],
    ["Length of stay", 3, round(cap["length_of_stay"][K], 1)],
    ["Prior admissions", 4, round(cap["prior_admissions"][K], 1)],
    ["Model", 5, round(cap["model"][K], 1)],
    ["Model + diagnosis", 6, ev["m0"]["captured200_gbm_with_diagnosis"]],
])

# 2. Capture curve: patients caught as capacity grows, every 10 up to 1,000.
names = {"prior_admissions": "Prior admissions", "model": "Model", "age": "Age band", "random": "Random pick"}
rows = [[k, label, round(cap[key][k - 1], 1)] for key, label in names.items() for k in range(10, 1001, 10)]
write("curve.csv", ["capacity", "method", "caught"], rows)

# 3. Better AUC, fewer patients reached.
write("auc.csv", ["version", "version_order", "auc", "caught"], [
    ["Without diagnosis · AUC 0.668", 1, round(ev["m0"]["auc_gbm"], 4), ev["m0"]["captured200_gbm"]],
    ["With diagnosis · AUC 0.673", 2, ev["m0"]["auc_gbm_with_diagnosis"], ev["m0"]["captured200_gbm_with_diagnosis"]],
])

# 4. The baseline decides the headline: lift at 200 against each comparison.
age, prior, model = cap["age"][K], cap["prior_admissions"][K], cap["model"][K]
write("lift.csv", ["comparison", "comparison_order", "lift"], [
    ["Model vs age", 1, round(model / age, 2)],
    ["Rule vs age", 2, round(prior / age, 2)],
    ["Model vs rule", 3, round(m0["lift200"], 2)],
])

write("facts.csv", ["model200", "prior200", "lift", "ci_lo", "ci_hi", "dx_loss"], [[
    model, round(prior, 1), round(m0["lift200"], 2), round(m0["ci"][0], 2), round(m0["ci"][1], 2),
    ev["m0"]["captured200_gbm"] - ev["m0"]["captured200_gbm_with_diagnosis"]]])
print(f"model {model} prior {prior:.1f} lift {m0['lift200']:.2f} [{m0['ci'][0]:.2f}, {m0['ci'][1]:.2f}]")
