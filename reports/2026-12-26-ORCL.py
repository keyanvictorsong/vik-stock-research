"""ORCL, 2026-12-24 regular close, USD per share. Standard library, no network.
Money and shares in 100 millions. See accompanying report for URLs and dates.
The optional adjacent CSV is Yahoo's unadjusted daily close and volume snapshot.
"""
import csv
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path
from statistics import mean

PRICE, LAST, YEAR_END, HIGH, LOW = 120.04, 120.46, 194.91, 328.33, 94.80
EPS_GUIDE = 8.10   # FY27 adjusted floor reference, not GAAP
# FY27 Q2 10-Q, FY26 10-K, quarterly release tables
DEBT, CASH, SECURITIES = 99.24 + 1249.27, 338.84, 8.54
PREF, SHARES, PARENT_BOOK = 49.54, 31.39447, 812.35
OCF, CAPEX, SALES, EBIT, INTEREST = 64.07, 308.25, 220.89, 74.30, 15.31
# FY26 + 1H27 - 1H26
LTM_OP = 206.06 + 141.58 - 90.08
LTM_DA = (76.23 + 73.25 - 30.55) + (16.71 + 3.81 - 8.26)
LTM_OCF = 319.77 + 295.10 - 102.06
LTM_CAPEX = 556.63 + 593.24 - 205.35
LTM_EPS = 1.27 + 1.45 + 1.56 + 1.58
# Cloud latest and prior-year revenue, group quarterly OCF & gross PP&E,
# group trailing four-quarter OCF & gross PP&E. ORCL Nov, others Sep.
PEERS = {
    'AWS': (459.84, 330.06, 424.22, 772.59, 1683, 2151.92),
    'Azure': (331.65, 223.84, 580, 393.67, 1829.35 + 580 - 450.57,
              1159.48 + 393.67 - 193.94),
    'Google Cloud': (307.09, 151.57, 422.90, 513.55, 1795.51, 1598.04),
    'OCI': (100.37, 40.79, OCF, CAPEX, LTM_OCF, LTM_CAPEX),
}
# Assumptions frozen at the prior review. No rolling the time horizon.
TAX, R, G, H, N, PREF_COST = .21, .11, .04, 2.45, 32, 3.24
H2_27, FY28, FY29 = -50, -60, 300
CASES = {'悲观': (1200, .24, 90, 12), '基础': (1650, .31, 80, 17),
         '乐观': (1900, .34, 70, 20)}


def earnings(sales, margin, interest, pe):
    eps = ((sales * margin - interest) * (1 - TAX) - PREF_COST) / N
    return eps, eps * pe, eps * pe / (1 + R)**H


def dcf(fcf=FY29, r=R, g=G, h2=H2_27, fy28=FY28):
    """Equity cash proxy; interest already paid. Assume zero net new debt."""
    if r <= g:
        raise ValueError('Discount rate must exceed terminal growth')
    terminal = (fcf - PREF_COST) * (1 + g) / (r - g)
    return ((h2 - PREF_COST / 2) / (1 + r)**(H - 2)
            + (fy28 - PREF_COST) / (1 + r)**(H - 1)
            + (fcf - PREF_COST + terminal) / (1 + r)**H) / N


def cents(x):
    return Decimal(str(x)).quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN)


def levels():
    # 2026-12-20 used two-decimal method values. Never round the mean first.
    cash, profit = cents(dcf()), cents(earnings(*CASES['基础'])[2])
    mid = (cash + profit) / 2
    return mid, cents(cash * Decimal('.8')), cents(mid * Decimal('.6'))


def history(first, second):
    path = Path(__file__).with_name('ORCL-20211227-20261224.csv')
    if not path.exists():
        print('未提供日线文件，略过历史统计')
        return
    with path.open(encoding='utf-8') as f:
        rows = [(x['date'], Decimal(x['close_usd'])) for x in csv.DictReader(f)]
    assert len(rows) == len(dict(rows)) == 1255 and rows == sorted(rows)
    assert rows[-1] == ('2026-12-24', cents(PRICE))
    assert rows[0][0] == '2021-12-27' and max(v for _, v in rows) == cents(HIGH)
    print(f'五年 {len(rows)} 日，最低 {min(rows, key=lambda x:x[1])[0]} '
          f'{min(v for _, v in rows)}，20 日均价 {mean(v for _, v in rows[-20:]):.2f}')
    for cutoff in (first, second, Decimal(89), Decimal(75)):
        groups = []
        for i, row in enumerate(rows):
            if row[1] < cutoff:
                if i == 0 or rows[i-1][1] >= cutoff:
                    groups.append([])
                groups[-1].append(row)
        print(f'收盘 < {cutoff} 共 {len(groups)} 段 / {sum(map(len,groups))} 日，'
              f'最近 {groups[-1][0][0]} 至 {groups[-1][-1][0]}')


def main():
    print(f'ORCL 2026-12-24 收 {PRICE:.2f} 美元，金额单位亿美元')
    print(f'较前次 {PRICE/LAST-1:+.2%}，年内 {PRICE/YEAR_END-1:+.2%}，'
          f'较高点 {PRICE/HIGH-1:+.2%}，低点后 {PRICE/LOW-1:+.2%}')
    print('云收入同比增量 / 增速 | 集团季度差额 / 覆盖率 | 近四季差额 / 覆盖率')
    for name, (now, old, c, k, tc, tk) in PEERS.items():
        print(f'{name} {now-old:.2f} / {now/old-1:.1%} | {c-k:+.2f} / {c/k:.1%} | '
              f'{tc-tk:+.2f} / {tc/tk:.1%}')
    # FY26 significant prepayments + H1 FY27 - H1 FY26. A stress test only.
    prepaid = 45.92 + 118.67 - 0
    print(f'甲骨文近四季预付增量 {prepaid:.2f}，机械剔除后覆盖率 '
          f'{(LTM_OCF-prepaid)/LTM_CAPEX:.1%}')
    print('借款 / 近四季经营现金（同表顺序）',
          ' / '.join(f'{debt/PEERS[key][4]:.2f}' for debt,key in
                     zip((1799.52,354.81,1261.18,DEBT),
                         ('AWS','Azure','Google Cloud','OCI'))))
    print(f'OCI 占集团收入增量 {(100.37-40.79)/(SALES-160.58):.1%}，'
          f'未来一年预计确认 RPO {6380*.15:.1f}')
    print('三个季末各自未来一年预计确认额（按约数）',
          ' / '.join(f'{total*share:.1f}' for total, share in
                     [(6380,.12), (6640,.13), (6380,.15)]))
    print(f'上半年 FCF {295.10-593.24:.2f}，全年推算 {295.10-593.24+H2_27:.2f}，'
          f'下半年所需经营现金 {900-593.24+H2_27:.2f} 至 {950-593.24+H2_27:.2f}')
    for cfo in (295.10, 295.10-118.67):
        print(f'假设下半年经营现金 {cfo:.2f}，全年开支 900 / 950 下的半年 FCF '
              f'{cfo-(900-593.24):.2f} / {cfo-(950-593.24):.2f}')
    net = DEBT - CASH - SECURITIES
    market = PRICE * SHARES
    ev = market + net + PREF
    print(f'借款 {DEBT:.2f}，净借款 {net:.2f}，市值 {market:.2f}，EV {ev:.2f}')
    print(f'利息覆盖 {EBIT/INTEREST:.2f} 倍，收入降 20% / 30% / 50% 后为',
          ' / '.join(f'{(EBIT-SALES*x*.70)/INTEREST:.2f}' for x in (.2,.3,.5)))
    print(f'近四季 GAAP PE {PRICE/LTM_EPS:.2f}，FY27 调整 PE {PRICE/EPS_GUIDE:.2f}，'
          f'PB {market/(PARENT_BOOK-PREF):.2f}，年化股息率 {2/PRICE:.2%}')
    print(f'EV/EBIT {ev/LTM_OP:.2f}，EV/EBITDA {ev/(LTM_OP+LTM_DA):.2f}，'
          f'FCF 收益率 {(LTM_OCF-LTM_CAPEX)/market:.2%}')
    for name, args in CASES.items():
        eps, exit_price, pv = earnings(*args)
        print(f'{name} FY29 EPS {eps:.2f}，期末 {exit_price:.2f}，现值 {pv:.2f}，'
              f'空间 {pv/PRICE-1:+.2%}')
    print(f'现金法 {dcf():.2f}，空间 {dcf()/PRICE-1:+.2%}')
    for r in (.10, .11, .12, .13):
        print(f'折现率 {r:.0%}，FY29 FCF 250 / 300 / 350 对应',
              ' / '.join(f'{dcf(f,r):.2f}' for f in (250,300,350)))
    print(f'永续增速 3% 时 {dcf(g=.03):.2f}，'
          f'只将 FY28 改为 -160 时 {dcf(fy28=-160):.2f}')
    rev, m, cost, multiple = CASES['基础']
    eps_req = PRICE * (1 + R)**H / multiple
    op_req = (eps_req*N + PREF_COST)/(1-TAX) + cost
    required = (PRICE-dcf(0))/(dcf(1)-dcf(0))
    print(f'现价需 FY29 FCF {required:.2f}，或 EPS {eps_req:.2f}，'
          f'固定利润率需收入 {op_req/m:.2f}，固定收入需利润率 {op_req/rev:.2%}')
    mid, first, second = levels()
    print(f'两法中点 {mid:.3f}，其六至七折 {mid*Decimal(".6"):.2f} 至 '
          f'{mid*Decimal(".7"):.2f}，现金法六至七折 {dcf()*.6:.2f} 至 {dcf()*.7:.2f}')
    for i, level in enumerate((first, second), 1):
        print(f'第 {i} 档 {level}，较现价 {float(level)/PRICE-1:+.2%}')
    history(first, second)


if __name__ == '__main__':
    main()
