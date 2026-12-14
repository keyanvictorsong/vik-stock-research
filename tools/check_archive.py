"""Check archive links and table parity. No network or third-party packages."""
import csv
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(root=ROOT):
    with (root / "valuations.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or rows != json.loads((root / "valuations.json").read_text(encoding="utf-8")):
        raise ValueError("CSV 与 JSON 记录不一致，或没有记录")
    seen = set()
    for row in rows:
        symbol = row["ticker"].strip().upper()
        if not symbol or symbol in seen:
            raise ValueError(f"空代码或重复代码 {symbol}")
        seen.add(symbol)
        stamp = row["last_updated"]
        if dt.date.fromisoformat(stamp).isoformat() != stamp:
            raise ValueError(f"{symbol} 日期应使用 YYYY-MM-DD")
        page = root / row["company_page"]
        if (page.parent.parent not in (root / "stocks", root / "etfs")
                or page.resolve() != page or not page.is_file()):
            raise ValueError(f"{symbol} 档案路径无效")
        body = page.read_text(encoding="utf-8")
        if stamp not in body or page.name not in page.with_name("README.md").read_text(encoding="utf-8"):
            raise ValueError(f"{symbol} 请核对档案日期和分类导航")
        report = row["latest_report"]
        if report:
            dest = root / "reports" / report
            if (dest.resolve() != dest or dest.parent != root / "reports"
                    or not dest.is_file() or report not in body):
                raise ValueError(f"{symbol} 最新报告不存在或未列入档案")
        elif "无存档报告" not in row["status"]:
            raise ValueError(f"{symbol} 缺少报告，需要注明原因")
    print(f"{len(seen)} 条记录通过。表格、档案日期、分类索引、报告路径已核对。")


if __name__ == "__main__":
    check()
