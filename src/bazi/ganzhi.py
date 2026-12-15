"""干支体系的基础数据表与确定性推导。

本模块只描述天干地支的固有属性（五行、阴阳、藏干、纳音、十神），
不涉及任何吉凶推断。
"""

from __future__ import annotations

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"

# 0=木 1=火 2=土 3=金 4=水
ELEMENTS = ("木", "火", "土", "金", "水")
STEM_ELEMENT = (0, 0, 1, 1, 2, 2, 3, 3, 4, 4)
BRANCH_ELEMENT = (4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4)

# 天干序号偶数为阳、奇数为阴；地支同理。
STEM_IS_YANG = tuple(i % 2 == 0 for i in range(10))
BRANCH_IS_YANG = tuple(i % 2 == 0 for i in range(12))

# 地支藏干（本气在前）
HIDDEN_STEMS = (
    (9,),           # 子: 癸
    (5, 9, 7),      # 丑: 己癸辛
    (0, 2, 4),      # 寅: 甲丙戊
    (1,),           # 卯: 乙
    (4, 1, 9),      # 辰: 戊乙癸
    (2, 4, 6),      # 巳: 丙戊庚
    (3, 5),         # 午: 丁己
    (5, 3, 1),      # 未: 己丁乙
    (6, 8, 4),      # 申: 庚壬戊
    (7,),           # 酉: 辛
    (4, 7, 3),      # 戌: 戊辛丁
    (8, 0),         # 亥: 壬甲
)

# 六十甲子纳音，按 (干支序号 // 2) 索引
NAYIN = (
    "海中金", "炉中火", "大林木", "路旁土", "剑锋金", "山头火",
    "涧下水", "城头土", "白蜡金", "杨柳木", "泉中水", "屋上土",
    "霹雳火", "松柏木", "长流水", "沙中金", "山下火", "平地木",
    "壁上土", "金箔金", "覆灯火", "天河水", "大驿土", "钗钏金",
    "桑柘木", "大溪水", "沙中土", "天上火", "石榴木", "大海水",
)


def ganzhi_index(stem: int, branch: int) -> int:
    """返回该干支在六十甲子中的序号（甲子=0）。"""
    if stem % 2 != branch % 2:
        raise ValueError(f"干支阴阳不匹配: {STEMS[stem]}{BRANCHES[branch]}")
    for i in range(60):
        if i % 10 == stem and i % 12 == branch:
            return i
    raise AssertionError("unreachable")


def nayin(stem: int, branch: int) -> str:
    return NAYIN[ganzhi_index(stem, branch) // 2]


def ten_god(day_stem: int, other_stem: int) -> str:
    """以日干为「我」，判断另一天干的十神。仅表示生克关系，不作推断。"""
    me = STEM_ELEMENT[day_stem]
    other = STEM_ELEMENT[other_stem]
    same = STEM_IS_YANG[day_stem] == STEM_IS_YANG[other_stem]
    if other == me:
        return "比肩" if same else "劫财"
    if (other + 1) % 5 == me:          # 生我者
        return "正印" if same else "偏印"
    if (me + 1) % 5 == other:          # 我生者
        return "食神" if same else "伤官"
    if (me + 2) % 5 == other:          # 我克者
        return "正财" if same else "偏财"
    if (other + 2) % 5 == me:          # 克我者
        return "正官" if same else "七杀"
    raise AssertionError("unreachable")
