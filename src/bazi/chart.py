"""四柱排盘：由公历时刻（北京时间）推导年月日时干支。

年柱以立春为界，月柱以十二「节」为界，日柱以北京时间 0 点换日，
时柱用五鼠遁。本模块只做确定性换算，不输出任何命理推断。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .calendar import julian_day_number, jie_boundaries, CN_TZ
from .ganzhi import STEMS, BRANCHES

# 甲子日基准：1949-10-01 为甲子日（干支序号 0）
_JIAZI_BASE_JDN = julian_day_number(1949, 10, 1)


@dataclass(frozen=True)
class Pillar:
    """一根柱，stem/branch 均为 0 起的序号。"""

    stem: int
    branch: int

    @property
    def name(self) -> str:
        return STEMS[self.stem] + BRANCHES[self.branch]

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Chart:
    """四柱结果。moment 为输入的北京时间，jie 为出生时所处的节。"""

    moment: datetime
    year: Pillar
    month: Pillar
    day: Pillar
    hour: Pillar
    jie: str

    def as_dict(self) -> dict:
        return {
            "moment": self.moment.strftime("%Y-%m-%d %H:%M:%S"),
            "year": self.year.name,
            "month": self.month.name,
            "day": self.day.name,
            "hour": self.hour.name,
            "jie": self.jie,
        }


def _day_pillar(moment: datetime) -> Pillar:
    jdn = julian_day_number(moment.year, moment.month, moment.day)
    index = (jdn - _JIAZI_BASE_JDN) % 60
    return Pillar(index % 10, index % 12)


def _hour_pillar(day_stem: int, hour: int) -> Pillar:
    """五鼠遁：日干定子时天干。晚子时（23 点）按次日日干起时柱。"""
    branch = ((hour + 1) // 2) % 12
    # 23:00-24:00 为晚子时，时柱用次日日干（日柱仍在 0 点才换）
    if hour == 23:
        day_stem = (day_stem + 1) % 10
    stem = (day_stem % 5 * 2 + branch) % 10
    return Pillar(stem, branch)


def _year_month_pillars(moment: datetime) -> tuple[Pillar, Pillar, str]:
    """年柱以立春分界；月柱以节分界。需要本年及相邻年的节气表。"""
    boundaries: list[tuple[datetime, int, str]] = []
    for year in (moment.year - 1, moment.year, moment.year + 1):
        boundaries.extend(jie_boundaries(year))
    boundaries.sort(key=lambda item: item[0])

    # 找到出生时刻之前最近的一个「节」
    current = None
    for boundary in boundaries:
        if boundary[0] <= moment:
            current = boundary
        else:
            break
    if current is None:  # 早于前一年小寒，理论上不会触发
        raise ValueError("出生时间超出节气表覆盖范围")

    _, month_branch, jie_name = current

    # 年柱：立春之前算上一年。立春在本表中的月支为 2（寅）。
    lichun = next(b for b in boundaries if b[1] == 2 and b[0].year == moment.year)
    bazi_year = moment.year if moment >= lichun[0] else moment.year - 1
    year_stem = (bazi_year - 4) % 10
    year_branch = (bazi_year - 4) % 12

    # 月干：五虎遁，年干甲己→丙寅，即 (年干 % 5) * 2 + 2 为寅月干。
    # 月支从寅(2)顺数，子(0)/丑(1)需按十二支回绕，故取模 12。
    month_stem = (year_stem % 5 * 2 + 2 + (month_branch - 2) % 12) % 10

    return Pillar(year_stem, year_branch), Pillar(month_stem, month_branch), jie_name


def from_datetime(moment: datetime) -> Chart:
    """由北京时间（naive 或 UTC+8 aware）推导四柱。"""
    if moment.tzinfo is not None:
        moment = moment.astimezone(CN_TZ).replace(tzinfo=None)

    year, month, jie = _year_month_pillars(moment)
    day = _day_pillar(moment)
    hour = _hour_pillar(day.stem, moment.hour)
    return Chart(moment, year, month, day, hour, jie)


def from_string(text: str) -> Chart:
    """从 'YYYY-MM-DD HH:MM' 或 'YYYY-MM-DD HH:MM:SS' 解析。"""
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return from_datetime(datetime.strptime(text, fmt))
        except ValueError:
            continue
    raise ValueError(f"无法解析时间：{text}，应为 'YYYY-MM-DD HH:MM'")
