"""命令行入口：python -m bazi "YYYY-MM-DD HH:MM" [--json]"""

import argparse
import json

from . import from_string


def main():
    parser = argparse.ArgumentParser(description="八字排盘（公历北京时间 → 四柱）")
    parser.add_argument("moment", help='时间，如 "2024-02-10 12:00"')
    parser.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = parser.parse_args()

    chart = from_string(args.moment)
    if args.json:
        print(json.dumps(chart.as_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"{chart.year.name}  {chart.month.name}  {chart.day.name}  {chart.hour.name}")
        print(f"节气：{chart.jie}")


if __name__ == "__main__":
    main()
