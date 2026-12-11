# Design Notes – Level 15

## Objective
Improve regression performance through synthetic helper
variables and compare the results against a baseline model.

## Feature Engineering
1. Discount ratio measures the relative discount.
2. Stock availability ratio measures available stock against
   warehouse capacity.
3. Price component applies a logarithmic transformation.
4. Date features extract month, weekday, and weekend status.
5. Sine and cosine components represent seasonal cycles.
6. Interaction features combine discount and product rating.
7. Marketing per price measures marketing spend relative to price.

## Model Comparison
A baseline linear regression model is compared with an
engineered-feature linear regression model.

Both models use the same training and test records.

Evaluation metrics:
- R-squared
- Mean Absolute Error

## Trade-offs
- More features can improve predictive performance but increase
  model complexity.
- Date transformations capture recurring patterns but may not
  represent real seasonal behavior.
- Ratios provide useful context but can become unstable when
  denominators are zero.
- Synthetic data makes experiments repeatable but limits
  real-world generalization.
- Linear regression is interpretable but may miss complex
  nonlinear relationships.

## Limitations
- The dataset is artificially generated.
- The model does not use real customer behavior.
- Feature engineering does not guarantee a higher R-squared.
- Results depend on the generated data and test split.

## Future Improvements
- Validate features using real product data.
- Try Random Forest and Gradient Boosting.
- Apply cross-validation.
- Perform feature importance analysis.
- Monitor model performance on new data.

## Security
- No hardcoded secrets.
- Validate numeric inputs.
- Reject invalid configuration paths.
- Keep dependencies in requirements.txt.
