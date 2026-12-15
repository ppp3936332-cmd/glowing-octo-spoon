"""排盘核心的回归测试。基准值由独立实现 lunar_python 导出，存于 golden.json。"""

import json
import sys
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bazi import from_datetime, from_string  # noqa: E402
from bazi.calendar import julian_day_number  # noqa: E402
from bazi.ganzhi import ganzhi_index, nayin, ten_god  # noqa: E402


class GoldenCases(unittest.TestCase):
    def test_golden_cases(self):
        path = Path(__file__).with_name("golden.json")
        for case in json.loads(path.read_text(encoding="utf-8")):
            with self.subTest(moment=case["moment"]):
                chart = from_string(case["moment"])
                self.assertEqual(
                    (chart.year.name, chart.month.name, chart.day.name, chart.hour.name),
                    (case["year"], case["month"], case["day"], case["hour"]),
                )


class KnownAnchors(unittest.TestCase):
    def test_jiazi_day_anchor(self):
        chart = from_string("1949-10-01 12:00")
        self.assertEqual(chart.day.name, "甲子")

    def test_lichun_year_boundary(self):
        # 立春前后年柱不同，月柱同为丙寅
        before = from_string("2024-02-04 10:00")
        after = from_string("2024-02-04 18:00")
        self.assertEqual(before.year.name, "癸卯")
        self.assertEqual(after.year.name, "甲辰")

    def test_jie_month_boundary(self):
        # 小暑前后月柱由午转未
        before = from_string("2024-07-06 20:00")
        after = from_string("2024-07-07 00:00")
        self.assertEqual(before.month.name, "庚午")
        self.assertEqual(after.month.name, "辛未")

    def test_day_rollover_at_midnight(self):
        late = from_string("2024-02-10 23:30")
        early = from_string("2024-02-11 00:30")
        self.assertEqual(late.day.name, "甲辰")
        self.assertEqual(early.day.name, "乙巳")


class Helpers(unittest.TestCase):
    def test_ganzhi_index(self):
        self.assertEqual(ganzhi_index(0, 0), 0)   # 甲子
        self.assertEqual(ganzhi_index(9, 11), 59)  # 癸亥

    def test_nayin(self):
        self.assertEqual(nayin(0, 0), "海中金")
        self.assertEqual(nayin(9, 11), "大海水")

    def test_ten_god(self):
        # 甲日干: 甲=比肩, 乙=劫财, 丙=食神, 庚=正官
        self.assertEqual(ten_god(0, 0), "比肩")
        self.assertEqual(ten_god(0, 1), "劫财")
        self.assertEqual(ten_god(0, 2), "食神")
        self.assertEqual(ten_god(0, 6), "正官")

    def test_timezone_aware_input(self):
        aware = datetime(2024, 2, 10, 12, 0, tzinfo=timezone(timedelta(hours=8)))
        self.assertEqual(from_datetime(aware).day.name, "甲辰")


if __name__ == "__main__":
    unittest.main()
