"""GOOGL 2026-12-24 收盘。Python 3 标准库，默认离线，无文件写入。
金额为亿美元、股数为亿股、股价为美元。日期与原件链接见同名报告。
可选参数 --history 从 Yahoo 重读历史日线，核对跌破次数和均线。
"""
from datetime import datetime, timezone
import json
import sys
from urllib.request import Request, urlopen

P, PREV, TOP, LOW, OLD = 292.91, 313.00, 402.62, 262.57, 268.85
# 公司各季业绩新闻稿，原始单位百万美元。云收入、上年同期、云营业利润、搜索及其他、上年同期。
QUARTERS = [
    ('2024Q4',11955,9192,2093,54034,48020),
    ('2025Q1',12260,9574,2177,50702,46156),
    ('2025Q2',13624,10347,2826,54190,48509),
    ('2025Q3',15157,11353,3594,56567,49385),
    ('2025Q4',17664,11955,5313,63073,54034),
    ('2026Q1',20028,12260,6598,60399,50702),
    ('2026Q2',24768,13624,8814,63271,54190),
    ('2026Q3',30709,15157,11121,63350,56567)]
CFO = [524.02,457.90,390.69,422.90]
CAPEX = [278.51,356.74,449.24,513.55]
SALES, EBIT = 1138.28+3572.69, 359.34+1210.42
TTM_FCF = sum(CFO)-sum(CAPEX)
# 2026Q3 10-Q 注3/4/6/11/12。按优先索偿处理可转优先股，无重复转股。
NET = 2650.98-903.84-1251.02-10.16-37.05
PREF = 3.85*50
INV = 903.84+1352.30
ASSETS = NET-PREF+INV*.50
SHARES = 125.0  # 假设，Q3 稀释加权平均 123.68
# 2027 假设。服务含搜索、视频广告、订阅等、网络。其他业务收入15，亏损合并扣除。
def value(search=2820, cloud=1850, cm=.32, sm=.41, mult=17,
          youtube=500, subs=640, cost=420, reg=20, credit=.5):
    services = search+youtube+subs+290
    revenue = services+cloud+15
    profit = services*sm+cloud*cm-cost-reg
    price = (profit*mult+NET-PREF+credit*INV)/SHARES
    return revenue, profit, price

def dcf(rate=.10, roic=.25, g=.035, tax=.19):
    """年末折现，2027–2040 显式期。前两年沿用前版情景，之后逐步降低再投资。"""
    assert rate > g and roic > g
    rev, profit, _ = value()
    flows = []
    floors = [1.1,.9,.75,.60,.50,.40]+[0]*6
    for i, growth in enumerate([0,.2,.18,.15,.13,.12,.11,.10,.09,.08,.07,.06,.05,.04]):
        rev *= 1+growth
        if i:
            profit = rev*(.32 if i == 1 else .33)
        after = profit*(1-tax)
        if i < 2:
            reinvest = (3214.68,3671.39)[i]-(540,850)[i]+(20,30)[i]
        else:
            reinvest = after*max(growth/roic, floors[i-2])
        flows.append(after-reinvest)
    pv = sum(f/(1+rate)**i for i,f in enumerate(flows,1))
    tv = after*(1+g)*(1-g/roic)/(rate-g)/(1+rate)**len(flows)
    return (pv+tv+ASSETS)/SHARES, tv/(tv+pv), flows

def history():
    def epoch(day):
        return int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())
    url = ('https://query1.finance.yahoo.com/v8/finance/chart/GOOGL?interval=1d'
           f'&period1={epoch("2021-12-24")}&period2={epoch("2026-12-25")}')
    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as r:
        data = json.load(r)['chart']['result'][0]
    prices = [(datetime.fromtimestamp(t, timezone.utc).date().isoformat(),round(c,2))
              for t,c in zip(data['timestamp'],data['indicators']['quote'][0]['close']) if c is not None]
    assert len(prices)==1255 and prices[-1]==('2026-12-24',P), '数据窗口变化，请检查数据源'
    print('窗口',prices[0],prices[-1],'最低',min(prices,key=lambda p:p[1]))
    for days in [20,50,200]:
        print(days,round(sum(c for _,c in prices[-days:])/days,2))
    for level in (228,215,210,200,190,179):
        segments = []
        below = False
        for day, c in prices:
            if c < level:
                if not below:
                    segments.append([day,day,0,c,day])
                row = segments[-1]
                row[1],row[2] = day,row[2]+1
                if c < row[3]:
                    row[3:] = c,day
            below = c < level
        print(level,'下穿',len(segments)-int(prices[0][1]<level),'天数',sum(x[2] for x in segments),segments)

def main():
    print(f'收盘 {P} 年内 {P/PREV-1:+.2%} 峰谷 {LOW/TOP-1:+.2%} 谷底至今 {P/LOW-1:+.2%} 较前评 {P/OLD-1:+.2%}')
    print('季度    云收入   同比   云营业利润  利润率  搜索及其他  同比')
    for q,c,y,o,s,z in QUARTERS:
        print(f'{q} {c/100:7.2f} {c/y-1:7.2%} {o/100:8.2f} {o/c:7.2%} {s/100:9.2f} {s/z-1:7.2%}')
    print('近四季单季FCF',*(f'{a-b:.2f}' for a,b in zip(CFO,CAPEX)))
    print(f'TTM 收入 {SALES:.2f} EBIT {EBIT:.2f} FCF {TTM_FCF:.2f} FCF率 {TTM_FCF/SALES:.2%}')
    cloud_oi = sum(row[3] for row in QUARTERS[-4:])/100
    print(f'TTM 云营业利润 {cloud_oi:.2f} 占集团 {cloud_oi/EBIT:.2%} 占服务加云 {cloud_oi/(cloud_oi+1594.22):.2%}')
    # 简单剔除投资收益，不重做递延税与优先股的两类法分配。
    adjusted = (344.55+2008.55-(23.02+1272.82)*.81)/SHARES
    print(f'剔股权损益粗估EPS {adjusted:.2f} 对应PE {P/adjusted:.2f} FY2027一致预期PE {P/15.47:.2f}')
    print(f'Q3 云营业利润同比 {11121/3594-1:+.2%} 云占新增收入 {15552/25231:.2%}')
    print(f'Q3 服务利润率 上年剔罚款 {(33527+3457)/87052:.2%} 本年 {39157/96302:.2%}')
    print(f'Anthropic 发行后 {1774959745/13366642276:.2%} SpaceX 季末 {555043560/13579000000:.2%}')
    print('以Q3乘四为起点，搜索少10%，假设每少1美元损失0.60美元营业利润')
    loss = 633.5*4*.1*.60
    for margin in [.25,.32,.362]:
        delta = 1850*margin-111.21*4
        print(f'云率 {margin:.1%} 新增 {delta:.2f} 搜索损失 {loss:.2f} 净额 {delta-loss:+.2f} 可抵搜索降幅 {delta/(633.5*4*.6):.2%}')
    print(f'保平云率 {(111.21*4+loss)/1850:.2%} 净资产调整 {ASSETS:.2f}')
    print('搜索边际损失率40/60/80%时保平云率',*(f'{(444.84+253.4*a)/1850:.2%}' for a in [.4,.6,.8]))
    print('2027情景   收入   EBIT    利润率  今日价值   相对收盘')
    for label,options in [('双弱',dict(search=2530,cloud=1440,cm=.24,mult=14)),
                          ('回收慢',dict(mult=14)),('基础',dict()),
                          ('双强',dict(search=3080,cloud=2170,cm=.37,mult=20))]:
        r,e,v = value(**options)
        print(f'{label} {r:7.0f} {e:8.2f} {e/r:7.2%} {v:8.2f} {v/P-1:+8.2%}')
    r,e,v = value()
    for p in (OLD,P,300,350,400):
        need = (p*SHARES-ASSETS)/17
        print(f'{p:.2f} 按17倍需EBIT {need:.2f} 同收入需利润率 {need/r:.2%} 同利润需 {17*need/e:.2f}倍')
    print(f'按基础利润率，现价需收入 {(P*SHARES-ASSETS)/17*r/e:.2f}，仅改云率需 {(.32+((P*SHARES-ASSETS)/17-e)/1850):.2%}')
    fair,term,flows = dcf()
    print(f'DCF {fair:.2f} 终值占比 {term:.2%} 2027至2030 FCFF',*(f'{x:.2f}' for x in flows[:4]))
    for w in [.095,.10,.105]:
        print(f'折现率 {w:.1%} 增量回报18/25/30%',*(f'{dcf(w,k)[0]:.2f}' for k in [.18,.25,.30]))
    simple = (sum(CFO)-525.35)/.05/SHARES
    slow = value(mult=14)[2]
    print(f'缩减扩张假设 {simple:.2f} DCF八折 {fair*.8:.2f} 基础八至八五折 {v*.8:.2f}–{v*.85:.2f}')
    print(f'若再扣股权薪酬，缩减扩张情景 {(sum(CFO)-525.35-70.71-233.38)/.05/SHARES:.2f}')
    band = (round(v*.8),round(v*.85),round(slow*.8),round(slow*.85))
    print('第一档 %.0f–%.0f 第二档 %.0f–%.0f'%band)
    print('触及各端点所需涨跌',*(f'{x/P-1:+.2%}' for x in band))
    print('收入跌20/30/50%时EBIT',*(f'{EBIT-SALES*x*.61:.2f}' for x in [.2,.3,.5]))
    assert abs(TTM_FCF-197.47)<.001 and abs(ASSETS-1384.48)<.001
    assert round(v,2)==268.73 and round(fair,2)==258.42 and band==(215,228,179,190)

if __name__ == '__main__':
    main()
    if '--history' in sys.argv:
        history()
