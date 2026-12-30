# Wine price predictor

Use Python 3.13 in a virtual environment. From the project directory:

```sh
python -m pip install -r requirements.txt
python app.py
```

On Windows, `python app.py` uses the local `.venv` when launched with system Python.
You can also run `.\.venv\Scripts\python.exe app.py` without activating PowerShell scripts.
Run only one server at a time. Press Ctrl+C in the server terminal to stop it.
In VS Code, choose
**Python: Select Interpreter** and select `.venv\Scripts\python.exe`.

Open http://127.0.0.1:5000. The local Flask server loads the fitted pipeline from
`models/wine_price.joblib` at startup. Use only a trusted model file. The raw
dataset and training notebooks are not required to serve predictions.

The opening example is Cinnabar Cabernet Franc (2014). Enter a score of 80–100,
a winery, variety, country and state or province. Vintage and region are optional.
Predictions are in USD per bottle, based on historical reviews. Unknown categories
are accepted but may give less informative estimates.

Run `python -m unittest test_app` to check the saved model and form.
