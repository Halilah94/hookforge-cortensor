import unittest

from hookforge.core import build_brief_offline, plan_timing, platform_checklist, score_title


class TestCore(unittest.TestCase):
    def test_score_rewards_number_and_curiosity(self):
        weak = score_title("my video")
        strong = score_title("3 mistakes you keep making?")
        self.assertGreater(strong["score"], weak["score"])
        self.assertTrue(0 <= strong["score"] <= 100)

    def test_timing_covers_duration_in_order(self):
        beats = plan_timing(30)
        self.assertEqual(beats[0]["start_s"], 0.0)
        self.assertEqual(beats[-1]["end_s"], 30.0)
        for prev, cur in zip(beats, beats[1:]):
            self.assertEqual(prev["end_s"], cur["start_s"])

    def test_platform_checklist_known_and_unknown(self):
        self.assertEqual(platform_checklist("Douyin")["aspect"], "9:16 vertical")
        self.assertIn("checks", platform_checklist("somewhere-else"))

    def test_offline_brief_is_labelled_and_complete(self):
        brief = build_brief_offline("Shenzhen history", "history fans", "douyin", 30)
        self.assertIn("OFFLINE", brief)
        for section in ("Recommended hook", "Beat sheet", "Pre-publish checklist", "Risks"):
            self.assertIn(section, brief)


if __name__ == "__main__":
    unittest.main()
