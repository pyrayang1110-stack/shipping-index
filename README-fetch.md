# 国内指数抓取方法（上海航运交易所官网）

验证日期：2026-12-25。接口公开、无需登录、返回 JSON，可自动抓。

## 接口

```
GET https://en.sse.net.cn/currentIndex?indexName=<type>
```

- 注意：`www.sse.net.cn/currentIndex` 需登录跳转；英文站 `en.sse.net.cn` 同接口公开。
- 中文查询页（给人看）：`https://www.sse.net.cn/index/singleIndex?indexType=<type>`
  例：https://www.sse.net.cn/index/singleIndex?indexType=cbcfi

| type | 指数 | 频率 | 备注 |
|---|---|---|---|
| cbfi | CBFI 中国沿海散货运价指数 | 周度 | 含煤炭/粮食/金属矿石/油品货种指数及各航线指数点 |
| cbcfi | CBCFI 中国沿海煤炭运价指数 | 日度 | 只有综合指数公开，煤炭航线元/吨返回 null（不公开） |
| cbofi | CBOFI 中国沿海金属矿石运价指数 | 日度 | 含 5 条矿石航线市场运价 元/吨 |
| cbgfi | CBGFI 中国沿海粮食运价指数 | 周度 | 含 3 条粮食航线运价 元/吨 |
| cdi | CDI 中国沿海散货船舶日租金指数 | 日度 | 含 6 种船型日租金 元/天（TCE），基期 2021-01-29=1000 |

## 返回结构

```json
{"status":1,"msg":"Successfully obtained index data","data":{
  "currentDate":"2026-12-24","lastDate":"2026-12-23",
  "lineDataList":[
    {"properties":{"lineName_ZH":"综合指数","shipType_ZH":"","unit_ZH":"点"},
     "currentContent":1334.62,"lastContent":1335.26,"absolute":-0.64,"percentage":-0.0479},
    ...航线/船型行，properties 含 lineName_ZH/shipType_ZH/DWT_ZH/unit_ZH
  ]}}
```

- `lineDataList[0]` 为综合指数；其余为航线或船型。
- `percentage` 单位为 %（如 -0.0479 表示 -0.05%）。

## 更新看板

```bash
cd ~/workspace/shipping-index-site
python3 fetch_sse.py   # 抓 5 个指数，更新 data.json 的 domestic 部分并打印最新值
```

然后把 `data.json`（及有改动时的 `index.html`）推送到 GitHub 仓库
`pyrayang1110-stack/shipping-index` 的 main 分支，GitHub Pages 约 1 分钟生效：
https://pyrayang1110-stack.github.io/shipping-index/

每晚播报任务同步更新国内数据时，跑上面脚本 + 推送 data.json 即可。
抓取失败时不要编造数据，保留旧值并标注日期。

## 2026-12-25 抓到的最新值（官网）

- CBFI 1377.12（+83.37，+6.44%）2026-12-18 周度
- CBCFI 1334.62（-0.64，-0.05%）2026-12-24 日度
- CBOFI 1133.02（+1.38，+0.12%）2026-12-23 日度
- CBGFI 1427.81（+127.40，+9.80%）2026-12-18 周度
- CDI 4411.06（-18.28，-0.41%）2026-12-24 日度
