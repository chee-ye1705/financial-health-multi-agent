import unittest

from research.reconcile import aggregate, load_snapshot, summarize


def example(**updates):
    return dict({"ma_nh": "DEMO", "ma_ky": "FY2023", "ma_bien": "sample",
                 "v0_tt": "UOC_LUONG", "khop_truoc": "False",
                 "khop_sau": "True", "nguon_dich": "V1"}, **updates)


class TestReconciliation(unittest.TestCase):
    def test_snapshot(self):
        counts = load_snapshot()
        self.assertEqual(summarize(counts), (12593, 10292, 11311, 1081, 62))
        self.assertEqual(summarize(counts, 0)[:3], (33744, 26846, 29468))

    def test_split_uses_reporting_year_and_paired_flags(self):
        counts = aggregate([example(), example(ma_ky="2022Q4"),
                            example(ma_ky="2023Q1", khop_truoc="True",
                                    khop_sau="False", nguon_dich="V2")])
        self.assertEqual(summarize(counts), (2, 1, 1, 1, 1))

    def test_exclude_unavailable_target_and_non_estimates(self):
        rows = [example(v0_tt="CO"), example(ma_ky="FY2024", khop_truoc="",
                                             khop_sau="", nguon_dich="")]
        self.assertFalse(aggregate(rows))

    def test_reject_duplicates_and_missing_flags(self):
        with self.assertRaises(ValueError):
            aggregate([example(), example()])
        with self.assertRaises(ValueError):
            aggregate([example(khop_sau="")])
