"""公历日期与干支历之间的确定性换算，含二十四节气时刻计算。

所有时间输入均按北京时间（UTC+8）处理。节气基于太阳视黄经，
使用 Meeus 低精度太阳坐标算法，1900-2100 年内误差通常在 1 分钟以内。
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

CN_TZ = timezone(timedelta(hours=8))
J2000 = 2451545.0  # 2000-01-01 12:00 TT

# 十二「节」（非「气」），按太阳视黄经度数排列；八字月柱以节为界。
JIE_LONGITUDE = (315, 345, 15, 45, 75, 105, 135, 165, 195, 225, 255, 285)
JIE_BRANCH = (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 0, 1)  # 立春→寅 ... 小寒→丑
JIE_NAME = ("立春", "惊蛰", "清明", "立夏", "芒种", "小暑",
            "立秋", "白露", "寒露", "立冬", "大雪", "小寒")

# ΔT = TT - UT（秒），每 10 年一个节点，中间线性插值。
_DELTA_T_NODES = {
    1900: -2.8, 1910: 10.4, 1920: 21.2, 1930: 24.0, 1940: 24.3,
    1950: 29.1, 1960: 33.1, 1970: 40.2, 1980: 50.5, 1990: 56.9,
    2000: 63.8, 2010: 66.1, 2020: 69.4, 2030: 71.0, 2040: 72.5,
    2050: 74.0, 2100: 80.0,
}


def delta_t(year: int) -> float:
    """返回给定年份的 ΔT（秒），线性插值。"""
    if year <= min(_DELTA_T_NODES):
        return _DELTA_T_NODES[min(_DELTA_T_NODES)]
    if year >= max(_DELTA_T_NODES):
        return _DELTA_T_NODES[max(_DELTA_T_NODES)]
    lo = max(y for y in _DELTA_T_NODES if y <= year)
    hi = min(y for y in _DELTA_T_NODES if y >= year)
    if lo == hi:
        return _DELTA_T_NODES[lo]
    ratio = (year - lo) / (hi - lo)
    return _DELTA_T_NODES[lo] * (1 - ratio) + _DELTA_T_NODES[hi] * ratio


def julian_day_number(year: int, month: int, day: int) -> int:
    """公历日期对应的儒略日数（整数，以正午为界）。"""
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def sun_apparent_longitude(jd_tt: float) -> float:
    """太阳视黄经（度，0-360）。Meeus《Astronomical Algorithms》第25章低精度算法。

    精度约 ±0.01°（对应节气时刻约 ±15 分钟）；1900-2100 年内可用。
    """
    t = (jd_tt - J2000) / 36525.0
    mean_lon = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    mean_anomaly = math.radians(
        357.52911 + 35999.05029 * t - 0.0001537 * t * t
    )
    center = (
        (1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(mean_anomaly)
        + (0.019993 - 0.000101 * t) * math.sin(2 * mean_anomaly)
        + 0.000289 * math.sin(3 * mean_anomaly)
    )
    true_lon = mean_lon + center
    omega = math.radians(125.04 - 1934.136 * t)
    return (true_lon - 0.00569 - 0.00478 * math.sin(omega)) % 360.0


def solar_term_jd(year: int, target_degree: int) -> float:
    """某年太阳视黄经到达 target_degree 的儒略日（TT 尺度），牛顿迭代求解。"""
    jd_jan1 = float(julian_day_number(year, 1, 1)) - 0.5
    t = (jd_jan1 - J2000) / 36525.0
    lon_at_start = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    delta = (target_degree - lon_at_start) % 360.0
    jd = jd_jan1 + delta / 0.9856  # 太阳日行约 0.9856°

    for _ in range(12):
        diff = (target_degree - sun_apparent_longitude(jd) + 180.0) % 360.0 - 180.0
        if abs(diff) < 1e-9:
            break
        jd += diff / 0.9856
    return jd


def solar_term_beijing(year: int, target_degree: int) -> datetime:
    """某节气对应的北京时间（naive datetime，UTC+8 墙上时间）。"""
    jd_tt = solar_term_jd(year, target_degree)
    dt_utc = datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(
        days=jd_tt - J2000 - delta_t(year) / 86400.0
    )
    return dt_utc.astimezone(CN_TZ).replace(tzinfo=None)


def jie_boundaries(year: int) -> list[tuple[datetime, int, str]]:
    """返回该年 12 个「节」的 (北京时间, 月支序号, 名称)，按时间排序。"""
    return sorted(
        (solar_term_beijing(year, deg), branch, name)
        for deg, branch, name in zip(JIE_LONGITUDE, JIE_BRANCH, JIE_NAME)
    )
