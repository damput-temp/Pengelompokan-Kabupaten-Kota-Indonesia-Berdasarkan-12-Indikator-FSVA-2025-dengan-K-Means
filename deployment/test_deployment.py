"""Pengujian otomatis deployment K-Means FSVA 2025 versi revisi native."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

DEPLOY_DIR = Path(__file__).resolve().parent
if str(DEPLOY_DIR) not in sys.path:
    sys.path.insert(0, str(DEPLOY_DIR))

import deployment_utils as du  # noqa: E402


class TestNativeDeployment(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.assets = du.load_assets()

    def test_no_sklearn_dependency(self) -> None:
        for file_path in [
            DEPLOY_DIR / "app.py",
            DEPLOY_DIR / "deployment_utils.py",
            DEPLOY_DIR / "train_model.py",
            DEPLOY_DIR.parent / "native_kmeans.py",
        ]:
            content = file_path.read_text(encoding="utf-8")
            self.assertNotIn("sklearn", content, f"Ditemukan sklearn pada {file_path.name}")

    def test_no_manual_prediction_functions(self) -> None:
        self.assertFalse(hasattr(du, "predict_profile"))
        self.assertFalse(hasattr(du, "validate_values"))

    def test_total_514_regions_and_cluster_sizes(self) -> None:
        df = self.assets["dataset"]
        self.assertEqual(len(df), 514)
        self.assertEqual(int((df["cluster"] == 0).sum()), 422)
        self.assertEqual(int((df["cluster"] == 1).sum()), 92)

    def test_get_cluster_members(self) -> None:
        c0 = du.get_cluster_members(self.assets, cluster=0)
        c1 = du.get_cluster_members(self.assets, cluster=1)
        self.assertEqual(len(c0), 422)
        self.assertEqual(len(c1), 92)
        self.assertIn("jarak_ke_centroid_sendiri", c0.columns)


if __name__ == "__main__":
    unittest.main(verbosity=2)
