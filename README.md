"""
Sentinel — SHAP explainability (V2)

Wraps a shap.TreeExplainer around the trained model so /api/predict can
return real per-prediction feature attributions instead of the old
frontend heuristic (which just sorted raw V-values by magnitude — not a
model explanation, just a guess).
"""

import numpy as np
import shap


class Explainer:
    def __init__(self, model, feature_names):
        self.feature_names = feature_names
        self._explainer = shap.TreeExplainer(model)

    def top_factors(self, feature_vector, n=5):
        """feature_vector: 2D array, shape (1, n_features), same order used
        at training time (V1..V28, scaled Amount).

        Returns the top-n features by |SHAP value| pushing this specific
        prediction toward "fraud", each signed so the frontend can show
        direction (pushes risk up vs. down), not just magnitude.
        """
        raw = self._explainer.shap_values(feature_vector)
        arr = np.array(raw)

        # shap can return shape (1, n_features, n_classes) or a list of
        # per-class arrays depending on version/model — normalize both to
        # a flat (n_features,) vector of contributions to the fraud class (1).
        if arr.ndim == 3:
            fraud_contrib = arr[0, :, 1]
        elif arr.ndim == 2:
            fraud_contrib = arr[0]
        else:
            raise ValueError(f"Unexpected SHAP output shape: {arr.shape}")

        order = np.argsort(-np.abs(fraud_contrib))[:n]
        return [
            {
                "feature": self.feature_names[i],
                "shap_value": round(float(fraud_contrib[i]), 5),
                "direction": "increases_risk" if fraud_contrib[i] > 0 else "decreases_risk",
            }
            for i in order
        ]
