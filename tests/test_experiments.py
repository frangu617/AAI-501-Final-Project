"""Check split integrity and training-only handling of unseen categories."""

import importlib.util
from pathlib import Path
import unittest

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "experiments", ROOT / "src/run_experiments.py"
)
EXP = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EXP)


class ExperimentTests(unittest.TestCase):
    def test_no_duplicate_leakage(self):
        data, audit = EXP.load_data(
            ROOT / "dataset/online_shoppers_intention.csv"
        )
        self.assertEqual(audit["raw_rows"], 12330)
        self.assertEqual(len(data), 12205)
        train, test = train_test_split(
            data, test_size=0.2, random_state=42, stratify=data.Revenue
        )
        self.assertFalse(set(train.index) & set(test.index))
        train_hash = set(
            pd.util.hash_pandas_object(train[EXP.FEATURES], index=False)
        )
        test_hash = set(
            pd.util.hash_pandas_object(test[EXP.FEATURES], index=False)
        )
        self.assertFalse(train_hash & test_hash)

    def test_training_only_scaling_and_unseen_category(self):
        columns = ["ProductRelated", "Month"]
        transformer = EXP.preprocessor(columns)
        training = pd.DataFrame(
            {"ProductRelated": [0.0, 2.0], "Month": ["May", "May"]}
        )
        transformer.fit(training)
        future = pd.DataFrame({"ProductRelated": [100.0], "Month": ["New"]})
        result = transformer.transform(future)
        self.assertTrue(np.isfinite(result).all())
        self.assertAlmostEqual(result[0, 0], 99.0)
        self.assertEqual(result[0, 1], 0.0)
        self.assertNotIn("Revenue", transformer.feature_names_in_)


if __name__ == "__main__":
    unittest.main()
