import sys
from datetime import date
from pathlib import Path

# Windows terminals may default to a different Python than the project.
if __name__ == "__main__" and sys.platform == "win32" and sys.prefix == sys.base_prefix:
    python = Path(__file__).resolve().parent / ".venv" / "Scripts" / "python.exe"
    if python.is_file() and python != Path(sys.executable):
        import subprocess

        try:
            sys.exit(subprocess.call([str(python), str(Path(__file__).resolve()), *sys.argv[1:]]))
        except KeyboardInterrupt:
            sys.exit(130)

import joblib
import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
model = joblib.load(Path(__file__).parent / "models" / "wine_price.joblib")

# Use the fitted encoder's spellings, even when a visitor types in lowercase.
_, cat_pipeline, fields = model[0].transformers_[1]
choices = {
    field: {str(value).casefold(): str(value) for value in levels}
    for field, levels in zip(fields, cat_pipeline[-1].categories_)
}
example = dict(points="90", vintage="2014", country="US", province="California",
               region_1="Lodi", variety="Cabernet Franc", winery="Cinnabar")


@app.get("/healthz")
def health():
    # Model loading completes before this worker can serve requests.
    return {"status": "ok"}


@app.get("/suggest/<field>")
def suggest(field):
    query = request.args.get("q", "").strip().casefold()
    options = choices.get(field, {})
    matches = [value for key, value in options.items() if query in key]
    matches.sort(key=lambda name: not name.casefold().startswith(query))
    return matches[:15]


@app.route("/", methods=["GET", "POST"])
def index():
    year = date.today().year
    if request.method == "GET" and request.args.get("example") != "1":
        return render_template("index.html", wine={}, year=year, price=None)

    source = request.form if request.method == "POST" else example
    wine = {key: source.get(key, "").strip() for key in example}
    errors = []
    for field, label, low, high in [("points", "Score", 80, 100), ("vintage", "Vintage", 1900, year)]:
        value = wine[field]
        if field == "vintage" and not value:
            continue
        if not value.isdecimal() or len(value) > 4 or not low <= int(value) <= high:
            errors.append(f"{label} must be a whole number between {low} and {high}.")
    for field in fields:
        value = wine[field]
        wine[field] = choices[field].get(value.casefold(), value)
        if len(value) > 150:
            errors.append("Use 150 characters or fewer for each field.")
    if not all(wine[f] for f in ["country", "province", "variety", "winery"]):
        errors.append("Enter a winery, grape variety, country and province.")

    price = None
    if not errors:
        row = dict(wine, points=int(wine["points"]),
                   vintage=int(wine["vintage"]) if wine["vintage"] else float("nan"),
                   region_1=wine["region_1"] or float("nan"))
        price = f"{float(model.predict(pd.DataFrame([row]))[0]):,.2f}"

    return render_template("index.html", wine=wine, price=price, year=year,
                           errors=errors), 400 if errors else 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
