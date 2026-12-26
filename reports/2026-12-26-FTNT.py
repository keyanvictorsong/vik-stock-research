"""FTNT | 2026-12-24 close | Python 3, offline.
pricing() needs no files. history() needs FTNT报表.csv (SEC companyfacts plus submissions) and two
price files you export from Yahoo yourself: FTNT历史.csv (date,close,volume, 2016-12-27 on) and
FTNT早期收盘.csv (date,close, since IPO), both split-adjusted, beside this file. Sources in report.
Financial amounts in USD millions, shares in millions unless noted.
"""
import csv
from math import floor
from pathlib import Path
from statistics import median, mean

P, BEFORE = 202.14, 179.48
# FY25 + 9M26 - 9M25, per 10-K, 10-Q and the quarterly reconciliations
R = 6799.6 + 5975.9 - 4894.6
OCF = 2590.6 + 3066.7 - 1970.4
CAPEX = 364.8 + 212.8 - 322.0
FCF = OCF - CAPEX
SBC = 279.5 + 231.9 - 207.0
GP = 5470.7 + 4769.2 - 3954.9
OUT, N = 734.709741, 742.6     # cover outstanding vs diluted Q3 weighted average
NORM = FCF - SBC - (817.8 - 288.1) - (202.4 - 11.5) - 17
# Assumptions from 2026-12-17, same equity cash proxy and fixed share count.
CASES = [('压力',.08,.28,19),('基准',.14,.33,26),('乐观',.19,.36,33)]

def value(g=.14, m=.33, mult=26, k=.10, start=.32):
    flows = [R/N*(1+g)**t*(start+(m-start)*t/5) for t in range(1,6)]
    pv = sum(f/(1+k)**t for t,f in enumerate(flows,1))
    exit_price = flows[-1]*mult
    a = pv + exit_price/(1+k)**5
    b, last = pv, flows[-1]
    for t in range(6,11):
        last *= 1+g+(.03-g)*(t-5)/5
        b += last/(1+k)**t
    b += last*1.03/(k-.03)/(1+k)**10
    return (a+b)/2,a,b,flows[2],flows[4],exit_price,pv

def solve(fn, goal=P, lo=-.25, hi=1.3):
    assert fn(lo)<goal<fn(hi)
    for _ in range(80):
        mid = (lo+hi)/2
        if fn(mid)<goal:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2

def dcf10(f,g,k=.10):
    # Ten years constant per-share cash growth, 3% thereafter
    z = (1+g)/(1+k)
    return f*(sum(z**t for t in range(1,11))+z**10*1.03/(k-.03))

def band(v):
    return [floor(v*p+.5) for p in (.8,.9)]

def pricing():
    print(f'收盘 {P:.2f}  年内 {P/79.41-1:+.2%}  较上次 {P/BEFORE-1:+.2%}')
    print(f'收入 {R:.1f}  OCF {OCF:.1f}  资本开支 {CAPEX:.1f}  FCF {FCF:.1f}  SBC {SBC:.1f}')
    print(f'扣股酬后 {(FCF-SBC)/R:.2%}  再剔除增量与和解 {NORM/R:.2%}')
    print(f'市值 {P*OUT:.1f}  P/OCF {P*OUT/OCF:.2f}  稀释口径 {P*N/OCF:.2f}  210美元对应 {210*OUT/OCF:.2f}')
    print('情景   第3年/股  第5年/股  退出价  倍数法  永续法  均值  相对现价')
    for label,g,m,mult in CASES:
        fair,a,b,f3,f5,out,pv = value(g,m,mult)
        print(f'{label}   {f3:.2f}   {f5:.2f}   {out:.2f}   {a:.2f}   {b:.2f}   {fair:.2f}   {fair/P-1:+.2%}')
    base,a,b,f3,f5,out,pv = value()
    cons = value(k=.11,m=.30)[0]
    assert round(base,2)==111.14 and round(cons,2)==93.41
    print(f'仅折现11% {value(k=.11)[0]:.2f}  仅现金率28% {value(m=.28)[0]:.2f}  保守 {cons:.2f}')
    print(f'保守值六至七折 {cons*.6:.2f}–{cons*.7:.2f}  起点改用原始扣股酬率 {value(start=(FCF-SBC)/R)[0]:.2f}')
    for i,v in enumerate([base,cons],1):
        l,h = band(v)
        print(f'第{i}档 {l}–{h}  距上沿 {h/P-1:.2%}  距下沿 {l/P-1:.2%}')
    for price in (BEFORE,P):
        g = solve(lambda x:value(g=x)[0],price)
        print(f'{price:.2f} 隐含五年收入年增 {g:.2%}  第五年收入 {R*(1+g)**5:.1f}  每股现金 {value(g=g)[4]:.2f}')
    print(f'基准前五年现值 {pv:.2f}  单用倍数法撑现价需 {(P-pv)*1.1**5/f5:.2f} 倍')
    print(f'只改末年现金率的终点并线性过渡需 {solve(lambda m:value(m=m)[0]):.2%}')
    for label,g,m,mult in CASES:
        # IRR for the exit branch only, assuming full distribution of each modeled flow
        irr=solve(lambda x:-value(g,m,mult,k=x)[1],-P,lo=-.2,hi=.8)
        print(f'{label}若每年分出模型现金并按假设倍数退出，五年年化 {irr:.2%}')
    print('十年等速反推  起始每股  折现9%  折现10%  折现11%  按17%增长且折现10%的价值')
    for name,x in [('普通FCF',FCF),('扣股酬',FCF-SBC),('正常化',R*.32)]:
        f=x/N
        rates=[solve(lambda g:dcf10(f,g,k)) for k in (.09,.10,.11)]
        print(name,f'{f:.3f}',*(f'{r:.2%}' for r in rates),f'{dcf10(f,.17):.2f}')
    print('收入下滑20/30/50%后普通FCF',*(f'{FCF-GP*s:.1f}' for s in (.2,.3,.5)))
    print(f'Q4隐含服务收入 {5150-3792.8:.1f}–{5170-3792.8:.1f}  中点 {5160-3792.8:.1f}')

def read(name):
    with Path(__file__).with_name(name+'.csv').open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))

def history():
    rows=read('FTNT历史')
    docs=read('FTNT报表')
    early={r['date']:float(r['close']) for r in read('FTNT早期收盘')}
    prices={r['date']:float(r['close']) for r in rows}
    dates=list(prices)
    assert dates==sorted(dates) and len(dates)==len(rows)==2513
    assert prices['2026-12-24']==P and prices['2025-12-31']==79.41 and prices['2026-12-17']==BEFORE
    for r in docs:
        assert r['period']<r['release']<=r['filed']
        assert abs(float(r['ytd_m'])+float(r['prior_fy_m'])-float(r['prior_ytd_m'])-float(r['ttm_ocf_m']))<1e-6
    # At close, use only earlier calendar dates, even for early filings.
    ratios,lagged={},{}
    for t,p in prices.items():
        sh=max((r for r in docs if r['filed']<t),key=lambda r:r['filed'])
        cf=max((r for r in docs if r['release']<t),key=lambda r:r['release'])
        cap=p*int(sh['shares'])*int(sh['factor'])/1e6
        ratios[t]=cap/float(cf['ttm_ocf_m'])
        lagged[t]=cap/float(sh['ttm_ocf_m'])
    now=ratios[dates[-1]]
    assert abs(now-P*OUT/OCF)<1e-6
    initial=2448/743.648102
    print(f'上年末每股OCF {initial:.3f} → {OCF/OUT:.3f} ({OCF/OUT/initial-1:+.2%})')
    print(f'上年末至今倍数 {ratios["2025-12-31"]:.2f} → {now:.2f} ({now/ratios["2025-12-31"]-1:+.2%})')
    print(f'上期倍数 {ratios["2026-12-17"]:.2f}  假设回到十年中位 {median(ratios.values())*OCF/OUT:.2f}')
    all_prices={**early,**prices}
    assert len(all_prices)==4301 and max(all_prices.values())==P
    print(f'上市以来最高收盘 {max(all_prices,key=all_prices.get)}  共{len(all_prices)}日')
    print('十年P/OCF   日数  最低  中位  最高  最高日')
    for y in [str(x) for x in range(2016,2027)]+['']:
        ds=[t for t in dates if t.startswith(y)]
        a=[ratios[t] for t in ds]
        print(y or '合计',len(a),f'{min(a):.2f} {median(a):.2f} {max(a):.2f}',max(ds,key=ratios.get))
    print(f'不高于当前 {sum(v<=now for v in ratios.values())/len(dates):.2%}  更高天数 {sum(v>now for v in ratios.values())}')
    print('若均等季年报提交后才更新，最高',max(lagged,key=lagged.get),f'{max(lagged.values()):.2f}')
    five=[d for d in dates if d>='2021-12-25']
    print('五年',len(five),'日，最低',min(five,key=prices.get),min(prices[d] for d in five))
    for n in (100,89,84,75):
        below=[d for d in five if prices[d]<n]
        cross=[d for prev,d in zip(five,five[1:]) if prices[prev]>=n>prices[d]]
        print(f'<{n} 共{len(below)}日，期初已低于 {int(prices[five[0]]<n)}，新跌破{len(cross)}次，末次低于 {below[-1]}')
        print(' '.join(cross))
    for a,b in [('2021-11-04','2023-11-04'),('2021-12-27','2023-12-27'),('2023-07-17','2025-07-17'),('2023-08-03','2025-08-03'),('2025-02-05','2026-12-24'),('2025-02-19','2026-12-24'),('2026-07-14','2026-12-24')]:
        window=[t for t in dates if a<t<=b]
        low=min(window,key=prices.get)
        yr=max(t for t in window if t<=str(int(a[:4])+1)+a[4:])
        print(f'{a} {prices[a]:g} ({ratios[a]:.2f}倍)',end='')
        for t in dict.fromkeys([low,yr,window[-1]]):
            print(f' → {t} {prices[t]:g} ({prices[t]/prices[a]-1:+.2%})',end='')
        print()
    print('收盘均线20/50/200',*(f'{mean(list(prices.values())[-n:]):.2f}' for n in [20,50,200]))
    print('最近20日均量(万股)',round(mean(int(r['volume']) for r in rows[-20:])/1e4,1))
    print('财报次日',*(f'{prices[b]/prices[a]-1:+.2%}' for a,b in [('2023-08-03','2023-08-04'),('2026-10-28','2026-10-29')]))
    print('市场窗口  12月3日  12月18日  12月14日收盘至24日')
    # Yahoo close, 2026-12-02/03/14/17/18/24
    panel={'FTNT':[prices['2026-12-'+d] for d in ('02','03','14','17','18','24')],
           'CIBR':[102.22,110.74,105.01,111.60,116.36,119.20],
           'PANW':[404.58,461.91,430.13,465.99,487.45,500.95],
           'CRWD':[239.25,271.62,227.34,241.10,255.14,259.64],
           'NET':[329.98,373.65,311.54,366.05,374.83,396.92],
           'QQQ':[666.26,672.16,631.80,667.39,677.90,680.84]}
    for symbol,(a,b,c,d,e,f) in panel.items():
        print(symbol,f'{b/a-1:+.2%} {e/d-1:+.2%} {f/c-1:+.2%}')
    print('NVDA三段相对2021-11-29',*(f'{x/33.376-1:+.2%}' for x in [11.227,48.14,138.25]))

if __name__=='__main__':
    pricing()
    if all(Path(__file__).with_name(n+'.csv').exists() for n in ('FTNT历史','FTNT早期收盘','FTNT报表')):
        history()
    else:
        print('缺少日线文件，跳过历史部分。请按文件开头的说明自行导出')
