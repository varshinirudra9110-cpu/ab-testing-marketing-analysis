# A/B Testing & Marketing Campaign Analysis

Compares conversion performance of two marketing strategies (**Ad** vs **PSA**) using SQL, Python and statistical hypothesis testing.

**Dataset:** Kaggle - [Marketing A/B Testing](https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing)
**Tools:** Python (Pandas, SciPy, Matplotlib, Seaborn), SQL (SQLite)

## Business question
Does the ad campaign convert better than the PSA (control) group?

## Methods
- Data cleaning (duplicates, nulls, column standardising)
- SQL aggregation of conversion by group, day and hour
- Chi-square test (conversion rate), Welch t-test (ads per user), 95% confidence interval

## Dashboard
![Dashboard](outputs/dashboard.png)

## Key result
See `outputs/summary.txt` for the test statistics and recommendation.

## Run it
```bash
pip install -r requirements.txt
python ab_test_analysis.py
```
