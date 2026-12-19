# Causal Discovery Final Results (per sheet)

Data source: type_column_causal_blind.xlsx (sheets B1, B2 only).
Methods applied: pairwise Pearson/Spearman correlations, ANOVA and Levene tests against each categorical column, mutual-information screening (linear + nonlinear dependence), residual variance (squared-variable) checks, lagged cross-correlations (row order), and PC constraint-based discovery (causal-learn, Fisher-z, alpha=0.01).

## Sheet B1
Columns: K8V (categorical, 8 codes), C2M, M3N, F4R, D9Q, A7K (numeric).

Findings:
- K8V is statistically independent of every numeric column (ANOVA p>0.3, Levene p>0.6, MI ~0). It behaves as a pure noise/label column, not a causal variable.
- One weak but multiple-testing-robust dependence: M3N and D9Q (Pearson r = 0.067, p = 0.001, survives Bonferroni over 10 pairs). All other pairwise dependencies are at or below the noise level (C2M-A7K r=0.048 p=0.019; C2M-D9Q r=-0.042 p=0.038; both fail correction).
- No nonlinear, variance, rank-based, or lagged(row-order) dependence was detected beyond this single weak edge.

Causal conclusion:
- Supported graph: a single weak undirected link M3N -- D9Q; every other variable (C2M, F4R, A7K, K8V) is causally disconnected from the rest.
- Direction of M3N -- D9Q is NOT identifiable from this observational, essentially Gaussian, weak-signal data (no order determination is possible; effect size too small for reliable direction tests).
- Uncertainty: high. The r=0.067 edge is statistically real but very weak; a latent common cause producing this marginal association cannot be excluded.

## Sheet B2
Columns: V1-V5, V6 (numeric), CAT (categorical, 7 codes, no header row; column F is the type column).

Findings:
- CAT is independent of all numeric columns (ANOVA p>0.05 for all; MI ~0). No group-mean, variance, or dependence signal.
- Among the 6 numeric variables, the largest pairwise dependence is V1-V6 (r = 0.047, p = 0.017), which does NOT survive multiple-testing correction (15 pairs). All other pairs are at noise level.
- No nonlinear (MI), squared-variance, rank, or lagged dependence detected.

Causal conclusion:
- Supported graph: EMPTY -- all seven variables are mutually independent; no causal edges are recoverable from this data.
- Uncertainty: moderate-high. With n=2599 the data are consistent with six independent innovations plus an independent categorical label; any true edges, if present, are too weak (|r| <~0.05) to distinguish from noise.

## Cross-sheet statement
The two sheets were analyzed independently. The weak M3N-D9Q dependence in B1 is specific to B1 and does not carry to B2 (B2 shows no comparable structure).
