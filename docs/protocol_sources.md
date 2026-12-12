# Targeted source notes

Accessed 2026-12-13. These are bounded method checks, not completed systematic Related Work.
Versioned package behavior is tested locally; latest online pages can differ from installed
versions, especially calibration score defaults. No unverified PDF bibliography is labeled verified.

| ID | Source and scope read | Use / limit |
|---|---|---|
| S1 | [Official UCI dataset 350](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients): variables, code descriptions, attribution and license | Provenance/dictionary. Codes absent from the source keep undocumented status. |
| S2 | [scikit-learn calibration guide](https://scikit-learn.org/stable/modules/calibration.html): calibration fitting, disjoint data, sigmoid/isotonic and ranking discussion | Calibration isolation and caveats; implementation uses explicit custom score, not assumed latest sklearn behavior. |
| S3 | [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html): preprocessing leakage and pipelines | Fold-safe preprocessing. |
| S4 | [SHAP PermutationExplainer API](https://shap.readthedocs.io/en/latest/generated/shap.PermutationExplainer.html): callable, masker, seed, permutation explanation | Common probability callable; approximate computation, not proof of rank convergence. |
| S5 | [XGBoost Python API](https://xgboost.readthedocs.io/en/stable/python/python_api.html): sklearn estimator, CPU threads, early stopping monitoring | CPU control and explicit disabled early stopping; installed 3.1.2 tested. |
| S6 | [Guo et al. 2017, PMLR 70:1321–1330](https://proceedings.mlr.press/v70/guo17a.html): abstract and bibliographic record | Calibration context; neural-network findings are not evidence of an effect on this tabular dataset. ECE here is explicitly binary event calibration. |
| S7 | [Lundberg and Lee 2017, arXiv:1705.07874](https://arxiv.org/abs/1705.07874): abstract and bibliographic record | SHAP additive-attribution context; no claim to have reproduced theoretical results or read full paper. |

Dataset attribution: Yeh, I. (2009). Default of Credit Card Clients [Dataset]. UCI Machine
Learning Repository. DOI [10.24432/C55S3H](https://doi.org/10.24432/C55S3H), CC BY 4.0.
Dataset license does not assign a software license to this repository.
