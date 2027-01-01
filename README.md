# Wine Price Predictor

**[Try the live wine price predictor](https://wine-price-predictor-ur4x.onrender.com/)**

> **Note:** The live demo is hosted on Render and may take a moment to load after a period of inactivity.

Wine Price Predictor estimates the price of a bottle in US dollars from an expert review score and details about the wine. The project compares four regression models, examines what drives their predictions, and makes the best-performing model available through a Flask web app.

## Dataset

This project uses the [Wine Reviews dataset on Kaggle](https://www.kaggle.com/datasets/zynicide/wine-reviews/data). The [CSV used for the analysis](data/winemag-data-130k-v2.csv) contains 129,971 reviews from *Wine Enthusiast* covering wines from 43 countries. After removing exact duplicates and reviews without a recorded price, **111,593 reviews** remained.

Prices ranged from $4 to $3,300, with a median of $25. The [exploratory analysis](eda.ipynb) examines this skewed distribution and how missing prices vary by country.

## Methodology

- **Preprocessing.** Extracted vintage from wine titles, filled missing values, standardized numerical features, and one-hot encoded categorical features. Each cross-validation fold fitted its own preprocessing pipeline.
- **Model selection.** Reserved 30% of the data for testing. Compared Ridge regression, Random Forest, XGBoost, and LightGBM using five-fold cross-validation and randomized hyperparameter search on the training set.
- **Experiments.** Tested whether adding tasting notes with TF-IDF or predicting log-transformed prices improved accuracy. Used permutation importance and SHAP to examine how individual features influenced predictions.

The [modeling notebook](modeling.ipynb) contains the experiments and evaluation.

## Results

**XGBoost** achieved the highest mean validation R² (0.459) using seven structured features and the original dollar prices. The final model scored as follows on 33,478 held-out reviews.

| Test metric | Result |
| --- | ---: |
| R² | 0.5334 |
| Mean absolute error (MAE) | $12.42 |
| Root mean squared error (RMSE) | $28.57 |

Review score was the strongest predictor. Errors were larger for expensive wines. Predicting log prices reduced cross-validation MAE from $12.36 to $11.33, but lowered R² to 0.420. The app uses the original-price model because R² was the primary selection metric.

## Web Application

Enter the winery, grape variety, country, state or province, and review score (80–100). Vintage and region are optional. The form suggests matching names as you type.

Select **Predict price** to see the estimated price per bottle. Select **Load example** to try a 2014 Cinnabar Cabernet Franc rated 90 points. Its estimated price is **$28.44**. Estimates reflect historical review prices and may differ from current retail prices.

![Wine Price Predictor Web Application](images/wine-price-predictor.png)

## Setup

Python 3.13 is recommended. The [trained pipeline](models/wine_price.joblib) is included.

If you do not already have a local copy, clone the repository and enter the project folder.

```sh
git clone https://github.com/JordanJChan/wine-price-predictor.git
cd wine-price-predictor
```

From the project root, run these commands in a virtual environment.

```sh
python -m pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Technologies Used

Python, Jupyter Notebook, pandas, NumPy, Matplotlib, scikit-learn, XGBoost, LightGBM, joblib, Flask, HTML, CSS, JavaScript, Render
