"""抓台灣中油「主產品牌價」開放資料，更新 data/prices.json。

資料來源（政府資料開放平臺 dataset 6339）：
https://vipmbr.cpc.com.tw/CPCSTN/ListPriceWebService.asmx/getCPCMainProdListPrice_XML

抓不到或解析失敗時，不改動既有檔案並以非 0 結束（GitHub 會寄失敗通知）。
"""
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

URL = "https://vipmbr.cpc.com.tw/CPCSTN/ListPriceWebService.asmx/getCPCMainProdListPrice_XML"
OUT = Path(__file__).resolve().parent.parent / "data" / "prices.json"
TW = timezone(timedelta(hours=8))

# 產品名稱關鍵字 → 輸出代號（避開酒精汽油、海運、漁船等）
WANT = {
    "92": re.compile(r"92\s*無鉛"),
    "95": re.compile(r"95\s*無鉛"),
    "98": re.compile(r"98\s*無鉛"),
    "diesel": re.compile(r"超級柴油"),
}
SKIP = re.compile(r"酒精|海運|漁船|特種|航空|燃料油")


def local(tag):
    return tag.rsplit("}", 1)[-1]


def rows(root):
    """把每個「只含葉節點的元素」轉成 {欄位: 文字}。"""
    for el in root.iter():
        kids = list(el)
        if kids and all(len(list(k)) == 0 for k in kids):
            yield {local(k.tag): (k.text or "").strip() for k in kids}


def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    found, dates = {}, []
    for r in rows(root):
        name = r.get("產品名稱") or next((v for k, v in r.items() if "名稱" in k), "")
        if not name or SKIP.search(name):
            continue
        unit = r.get("計價單位", "")
        if unit and "公升" not in unit:
            continue
        price = None
        for k, v in r.items():
            if "牌價" in k and "日期" not in k:
                try:
                    price = float(v.replace(",", ""))
                except ValueError:
                    pass
        if price is None or not (10 <= price <= 100):
            continue
        for code, pat in WANT.items():
            if code not in found and pat.search(name):
                found[code] = price
                d = next((v for k, v in r.items() if "日期" in k), "")
                if d:
                    dates.append(d[:10].replace("/", "-"))
    missing = [k for k in WANT if k not in found]
    if missing:
        raise ValueError(f"找不到油品：{missing}")
    eff = max(dates) if dates else ""
    return found, eff


def period_of(eff):
    try:
        d = datetime.strptime(eff, "%Y-%m-%d")
    except ValueError:
        return ""
    end = d + timedelta(days=6)
    return f"{d:%Y/%m/%d}–{end:%m/%d}".replace("/0", "/")


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (fuel-calc price bot)"})
    with urllib.request.urlopen(req, timeout=40) as resp:
        body = resp.read()
    prices, eff = parse(body)
    data = {
        "source": "台灣中油 參考零售價",
        "effective": eff,
        "period": period_of(eff),
        "prices": prices,
        "checked_at": datetime.now(TW).isoformat(timespec="minutes"),
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print(f"更新失敗：{e}", file=sys.stderr)
        sys.exit(1)
