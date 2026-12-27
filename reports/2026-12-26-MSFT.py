"""Microsoft (MSFT), 2026-12-24 close. Offline, Python 3.9+ standard library.
USD billions and billions of shares, except per-share values. Input dates, links,
definitions and assumptions are in 2026-12-26-MSFT.md. No personal account data.
"""
from csv import DictReader
from dataclasses import dataclass, replace
from pathlib import Path
from statistics import mean

# Observed [P, Q, K, E, F]. FY26 + FY27 Q1 - FY26 Q1, years end June.
PRICE, OUT, DIL = 466.63, 7.427, 7.446
DEBT, LEASE, LIQUID, BOOK = 4.391 + 31.090, 70.973, 64.509, 470.509
REV = 331.839 + 92.279 - 77.673
GP = 225.465 + 62.559 - 53.630
OP = 155.237 + 45.915 - 37.961
NI = 133.749 + 36.629 - 27.747
ADJ_NI = 128.786 + 36.422 - 30.833
GAAP_EPS = 17.95 + 4.92 - 3.72
ADJ_EPS = 17.28 + 4.89 - 4.13
CFO = 182.935 + 58 - 45.057
PPE = 115.948 + 39.367 - 19.394
SBC = 12.405 + 3.134 - 2.983
PRINCIPAL = 3.101 + 1 - .639
DA = (34.3 + 11.1 - 7.1) + (4.7 + 1 - 1.5)
FCF = CFO - PPE
OWNER = FCF - SBC - PRINCIPAL
MC = PRICE * OUT
EV = MC + DEBT + LEASE - LIQUID
EPS27, EPS28 = 20.08, 24.28  # [F] 2026-12-21, estimates, not company guidance
CY_EPS = mean((EPS27, EPS28))
AZURE = 101.938 + 33.165 - 22.384
CAP26 = sum((34.9, 37.5, 31.9, 41.0))  # reported, incl. finance leases
CAP27 = 45.2 + 52 + 55 + 58  # only Q1 actual, Q2-Q4 scenarios

@dataclass(frozen=True)
class Case:
    sales: float              # CY2027
    net: float                # adjusted net margin, investment mark excluded
    pe: float                 # multiple of CY2027 EPS as of 2026-12-24
    growth: tuple             # revenue growth in percent, CY28..36
    margins: tuple            # cash available to equity / sales %, CY27..36
    discount: float           # cost of equity
    terminal: float

# All forecast inputs below are assumptions by Vik, not consensus.
BEAR = Case(407, .34, 17, (10,8,7,6,6,5,5,4,3.5), (7,9,12,15,17,18,19,20,21,22), .11, .025)
BASE = Case(430, .375, 22, (16,14,12,11,10,9,8,7,6), (11,15,19,22,24,26,27,28,28,28), .095, .035)
BULL = Case(447, .39, 26, (20,18,16,14,12,10,9,8,7), (14,18,23,26,29,30,31,32,32,32), .09, .04)

def value(c):
    assert len(c.growth) == 9 and len(c.margins) == 10 and c.discount > c.terminal
    eps = c.sales * c.net / DIL
    sales, pv = c.sales, 0
    for year, margin in enumerate(c.margins, 1):
        if year > 1:
            sales *= 1 + c.growth[year-2]/100
        discounted = sales * margin/100 / (1+c.discount)**year
        pv += discounted
    tv = discounted * (1+c.terminal)/(c.discount-c.terminal)
    dcf = (pv+tv)/DIL  # equity cash after interest and leases, no EV bridge
    return eps, eps*c.pe, dcf, mean((eps*c.pe, dcf)), tv/(pv+tv), sales

def ranges(rows, limit):
    runs = []
    for i, (day, p, _, _) in enumerate(rows):
        if p < limit:
            if i == 0 or rows[i-1][1] >= limit:
                runs.append([])
            runs[-1].append((day, p))
    return runs

def history(levels):
    filename = Path(__file__).with_name('2026-12-24-MSFT.csv')
    if not filename.exists():
        print('行情附件缺失，仅略过日线复核。')
        return
    with filename.open(encoding='utf-8') as f:
        rows = [(r['Date'], float(r['MSFT_Close_USD']), int(r['MSFT_Volume']),
                 float(r['NDX_Close'])) for r in DictReader(f)]
    assert len(rows) == 1255 and rows[-1][:2] == ('2026-12-24', PRICE)
    assert all(r[0] < s[0] for r,s in zip(rows, rows[1:]))
    d = {row[0]: row for row in rows}
    print(f"样本 {rows[0][0]} 至 {rows[-1][0]} 共 {len(rows)} 日，年内 {PRICE/d['2025-12-31'][1]-1:+.2%}")
    for a,b in [('11-04','11-20'),('11-20','12-15'),('11-04','12-15'),('12-15','12-24')]:
        x, y = d['2026-'+a], d['2026-'+b]
        print(f'2026-{a} 至 2026-{b}  MSFT {y[1]/x[1]-1:+.2%}  NDX {y[3]/x[3]-1:+.2%}')
    for level in levels:
        runs = ranges(rows, level)
        count = sum(map(len,runs))
        entries = len(runs) - int(rows[0][1] < level)
        if not count:
            print(f'<{level} 无记录')
            continue
        day,p = min((x for r in runs for x in r), key=lambda x:x[1])
        print(f'<{level} 共{count}日 {len(runs)}段 新下穿{entries}次 最低{day} {p:.2f} 最近{runs[-1][0][0]}至{runs[-1][-1][0]}')
    print('收盘均线 50/200 日 %.2f/%.2f，20日均量 %.2f 百万股' %
          (mean(x[1] for x in rows[-50:]),mean(x[1] for x in rows[-200:]),mean(x[2] for x in rows[-20:])/1e6))

def main():
    print(f'TTM 收入/毛利/经营利润/净利/调整净利 {REV:.3f} {GP:.3f} {OP:.3f} {NI:.3f} {ADJ_NI:.3f}')
    print(f'TTM Azure {AZURE:.3f} 占比 {AZURE/REV:.2%}，当季 OpenAI 商业收入占比 {10/92.279:.2%}')
    print(f'含融资租赁 CapEx FY26合计 {CAP26:.1f} FY27情景 {CAP27:.1f}，TTM {CAP26-34.9+45.2:.1f}')
    print(f'TTM CFO/PPE/FCF/扣股酬及租赁本金后 {CFO:.3f} {PPE:.3f} {FCF:.3f} {OWNER:.3f}')
    print(f'FCF率 {FCF/REV:.2%} 扣后率 {OWNER/REV:.2%} 净利转FCF {FCF/NI:.2%} FCF收益率 {FCF/MC:.2%}')
    print(f'市值 {MC:.2f} EV {EV:.2f} EV/EBIT {EV/OP:.2f} EV/EBITDA约 {EV/(OP+DA):.2f} EV/FCF {EV/FCF:.2f}')
    print(f'P/B {MC/BOOK:.2f} 年化股息率 {.98*4/PRICE:.2%} 利息覆盖 {OP/(3.051+.870-.698):.1f}x')
    print(f'TTM EPS及PE GAAP {GAAP_EPS:.2f}/{PRICE/GAAP_EPS:.2f} 调整 {ADJ_EPS:.2f}/{PRICE/ADJ_EPS:.2f}')
    print(f'FY27E/FY28E PE {PRICE/EPS27:.2f}/{PRICE/EPS28:.2f} CY27E近似EPS {CY_EPS:.2f} PE {PRICE/CY_EPS:.2f} PEG {PRICE/EPS27/((EPS28/EPS27-1)*100):.2f}')
    print('情景 CY27EPS 倍数法 股权DCF 等权价值 相对收盘 终值占DCF CY36收入')
    for name,c in [('保守',BEAR),('基础',BASE),('乐观',BULL)]:
        eps,pe,dcf,v,tv,s = value(c)
        print(f'{name} {eps:.2f} {pe:.2f} {dcf:.2f} {v:.2f} {v/PRICE-1:+.2%} {tv:.1%} {s:.1f}')
    eps,pe,dcf,v,*_ = value(BASE)
    levels = [10*round(v*k/10) for k in (.90,.80)]
    print(f'两档 {levels[0]}/{levels[1]} 对基础折让 {1-levels[0]/v:.2%}/{1-levels[1]/v:.2%} 距现价 {levels[0]/PRICE-1:+.2%}/{levels[1]/PRICE-1:+.2%}')
    print('保守价值六至七折 %.2f 至 %.2f' % tuple(value(BEAR)[3]*k for k in (.6,.7)))
    req = PRICE/BASE.pe
    print(f'仅按22倍撑现价 EPS {req:.2f} 收入 {req*DIL/BASE.net:.2f} 或430收入下净利率 {req*DIL/430:.2%}')
    print(f'等权撑现价所需PE {(2*PRICE-dcf)/eps:.2f} 或保持22倍所需DCF {2*PRICE-pe:.2f}')
    print(f'仅DCF撑现价，全部现金利润率需同比例放大 {PRICE/dcf:.3f}x，末年 {BASE.margins[-1]*PRICE/dcf:.2f}%')
    for r in (.085,.095,.105):
        print('基础DCF r=%.1f%% g=2.5/3.5/4.5%%' % (r*100),
              *(f'{value(replace(BASE,discount=r,terminal=t))[2]:.2f}' for t in (.025,.035,.045)))
    print('基础全期现金利润率少3个百分点，等权 %.2f' % value(replace(BASE,margins=tuple(m-3 for m in BASE.margins)))[3])
    print('静态收入下滑20/30/50%且费用全固定，TTM经营利润',*(f'{OP-REV*k:.2f}' for k in (.2,.3,.5)))
    history(levels)

if __name__ == '__main__':
    main()
