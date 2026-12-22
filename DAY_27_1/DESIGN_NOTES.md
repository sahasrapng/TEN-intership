
# Design Notes - Level 27

## Objective

Improve regression performance through synthetic helper-variable
engineering and evaluate the effect using held-out test data.

## Data Design

75,000 synthetic financial records are generated using a fixed
random seed for reproducibility.

The target is monthly savings.

## Feature Engineering

### Ratio features
- Rent-to-income ratio
- Debt-to-income ratio
- Disposable-income ratio
- Income per dependent

### Date features
- Month
- Quarter
- Day of week
- Day of year
- Cyclical month sine and cosine

### Interaction features
- Income multiplied by financial discipline
- Debt-to-income multiplied by income volatility

### Nonlinear features
- Squared income
- Squared age
- Estimated financial pressure

## Leakage Prevention

Monthly savings is excluded from both feature lists.

All engineered predictors are calculated from input variables.
No target-derived features are used.

## Model Evaluation

Both models use Linear Regression and the same train/test split.

Metrics:
- R-squared
- Mean Absolute Error
- Root Mean Squared Error

## Error Handling

The pipeline checks invalid configuration, missing columns,
empty datasets, invalid values and invalid test sizes.

## Edge Cases

Automated tests cover:
- Empty datasets
- Missing columns
- Negative income
- Invalid financial discipline
- Invalid record counts
- Invalid test size
- Small datasets
- Reproducibility
- Feature leakage

## Performance

Generation, validation, feature engineering and model training
are timed separately.

The final dataset memory usage is recorded.

## Trade-offs

- Linear Regression makes the effect of feature engineering
  easier to compare.
- Additional features increase computation and memory usage.
- Synthetic data is reproducible but cannot represent every
  real-world financial pattern.
- Date features may capture artificial seasonal relationships.
- Higher R-squared does not prove real-world predictive value.
- More features can increase overfitting risk.

## Security

- No credentials or API keys are required.
- Dependencies are audited.
- One known Pillow advisory is temporarily excluded in CI.
- The exception must be revisited after an upstream fix.
