#!/usr/bin/env python3
"""从上海航运交易所官网接口抓取国内干散货指数，更新 data.json 的 domestic 部分。
接口: https://en.sse.net.cn/currentIndex?indexName=<type>
type: cbfi(沿海散货综合,周度) cbcfi(煤炭,日度) cbofi(金属矿石) cbgfi(粮食) cdi(日租金,日度)
中文查询页: https://www.sse.net.cn/index/singleIndex?indexType=<type>
注意: www.sse.net.cn/currentIndex 需登录; en.sse.net.cn 同接口公开返回 JSON。
CBCFI 煤炭航线元/吨官网返回 null(不公开),只有综合指数; CDI 分船型租金接口有值。
用法: python3 fetch_sse.py   (在 shipping-index-site 目录)
"""
import json, urllib.request, pathlib

BASE = "https://en.sse.net.cn/currentIndex?indexName="
HERE = pathlib.Path(__file__).parent

def fetch(t):
    req = urllib.request.Request(BASE + t, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    assert d.get("status") == 1 and d.get("data"), f"{t}: {d}"
    return d["data"]

def comp(data):
    return data["lineDataList"][0]

def main():
    raw = {t: fetch(t) for t in ["cbfi", "cbcfi", "cbofi", "cbgfi", "cdi"]}
    meta = [
        ("cbfi", "CBFI", "中国沿海散货运价指数", "周度"),
        ("cbcfi", "CBCFI", "中国沿海煤炭运价指数", "日度"),
        ("cbofi", "CBOFI", "中国沿海金属矿石运价指数", "日度"),
        ("cbgfi", "CBGFI", "中国沿海粮食运价指数", "周度"),
        ("cdi", "CDI", "中国沿海散货船舶日租金指数", "日度"),
    ]
    indices = []
    for t, code, name, freq in meta:
        c = comp(raw[t])
        indices.append({"code": code, "name": name, "value": c["currentContent"],
                        "change": round(c["absolute"], 2) if c["absolute"] is not None else None,
                        "pct": round(c["percentage"], 2) if c["percentage"] is not None else None,
                        "date": raw[t]["currentDate"], "freq": freq,
                        "url": f"https://www.sse.net.cn/index/singleIndex?indexType={t}"})
    # 货种: CBFI 内含煤炭/粮食/金属矿石货种指数
    cargo = []
    for l in raw["cbfi"]["lineDataList"]:
        n = l["properties"]["lineName_ZH"]
        if n in ("煤炭货种指数", "粮食货种指数", "金属矿石货种指数"):
            cargo.append({"name": n, "value": l["currentContent"],
                          "pct": round(l["percentage"], 2), "date": raw["cbfi"]["currentDate"]})
    # 航线运价(元/吨): 矿石 CBOFI + 粮食 CBGFI 公开; 煤炭 CBCFI 航线官网为 null 不公开
    routes = []
    for t, cargo_name in [("cbofi", "金属矿石"), ("cbgfi", "粮食")]:
        for l in raw[t]["lineDataList"][1:]:
            if l["currentContent"] is None:
                continue
            p = l["properties"]
            routes.append({"route": p["lineName_ZH"].replace("-", " → "),
                           "cargo": f"{cargo_name} {p['shipType_ZH']}DWT",
                           "price": l["currentContent"], "unit": "元/吨",
                           "date": raw[t]["currentDate"]})
    # CDI 分船型日租金
    cdi_ships = []
    for l in raw["cdi"]["lineDataList"][1:]:
        if l["currentContent"] is None:
            continue
        p = l["properties"]
        cdi_ships.append({"ship": (p["shipType_ZH"] + " " + p.get("DWT_ZH", "")).strip(),
                          "rent": l["currentContent"], "change": l["absolute"],
                          "pct": round(l["percentage"], 2), "date": raw["cdi"]["currentDate"]})
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    data["domestic"] = {
        "source": "上海航运交易所官网 sse.net.cn（官方接口直抓）",
        "source_url": "https://www.sse.net.cn/index/singleIndex?indexType=cbcfi",
        "indices": indices, "cargo": cargo, "routes": routes, "cdi_ships": cdi_ships,
        "note": "国内数据直抓上海航运交易所官网：CBFI/CBGFI 周度，CBCFI/CBOFI/CDI 日度，每项标注日期。煤炭航线元/吨官网不公开（仅综合指数），航线表为官网公开的矿石与粮食运价。查询：sse.net.cn/index/singleIndex?indexType=cbfi（换 cbcfi/cbofi/cbgfi/cdi 查各指数）。",
    }
    (HERE / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for i in indices:
        print(i["code"], i["value"], i["change"], i["pct"], i["date"])
    print("cargo", len(cargo), "routes", len(routes), "cdi_ships", len(cdi_ships))

if __name__ == "__main__":
    main()
