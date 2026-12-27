"""CRWV | 十亿美元、十亿股、美元/股。2026-12-24 收盘。
用 python3 直接运行。报表、价格及假设来源在同名报告。无联网及文件读写。
"""
from math import floor

symbol = 'CRWV'
price, shares, debt, liquid, book, rev, cost, ebit, interest, cfo, capex = 57.05, .465847732+.090277992+.050, 41.600+5.273+.649, 4.122+.062+2.9604, 4.025, 3.661, 1.183, .207, .846, 5.638, 23.558
# ASSUMPTIONS: 2030 年收入、EBIT率、FCFF率、WACC、永续增长、EBIT倍数、
# 2029年末净债务、未来等效股数。后两项已包含爬坡期融资，不重复扣三年开支。
cases = {'压力': (28, 0.09, 0.05, 0.13, 0.01, 7, 85, 0.85),
         '基准': (45, 0.2, 0.14, 0.11, 0.03, 10, 70, 0.75),
         '顺利': (60, 0.26, 0.18, 0.1, 0.03, 13, 55, 0.75)}
years, required = 3, .13

def value(c):
    sales, op, margin, wacc, g, mult, nd, n = c
    assert wacc > g and n > 0
    factor = (1 + required)**years
    need = nd + n*price*factor
    def pv(ev):
        return max(0, ev-nd)/n/factor
    return (pv(sales*margin/(wacc-g)), pv(sales*op*mult),
            need*(wacc-g)/margin, need*(wacc-g)/sales)

def run():
    equity = price*shares
    nd = debt-liquid
    print(f'{symbol} 收盘 {price:.2f} 股数 {shares:.6f} 估算市值 {equity:.3f}')
    print(f'估算净债务 {nd:.3f} EV {equity+nd:.3f} EV/季收入年化 {(equity+nd)/(4*rev):.2f}x')
    print(f'季营业率 {ebit/rev:.2%} 营业利润/利息或财务费 {ebit/interest:.2f}x')
    print(f'报告期 CFO-购建 {cfo-capex:.3f} 季末账面权益/模型起始股数 {book/shares:.2f}')
    for shock in (.20, .30, .50):
        # 固定非直接成本，直接收入成本随收入同比下调。无税、非经营损益。
        after = ebit - shock*(rev-cost) - interest
        print(f'收入降{shock:.0%} 季营业利润扣利息或财务费 {after:.3f}')
    for name, c in cases.items():
        a,b,s,m = value(c)
        print(f'{name} 现金流 {a:.2f} ({a/price-1:+.1%}) EBIT法 {b:.2f} ({b/price-1:+.1%})')
    c = cases['基准']
    a,b,s,m = value(c)
    print(f'现价要求2030年收入 {s:.2f} 或按基准收入实现FCFF率 {m:.2%}')
    for shift in (-.02,.02):
        alt = list(c)
        alt[2] += shift
        print(f'FCFF率 {alt[2]:.0%} 时现金流法 {value(alt)[0]:.2f}')
    print(f'净债务多20%且股数多20%时 {value(c[:-2]+(c[-2]*1.2,c[-1]*1.2))[0]:.2f}')
    if symbol == 'CRWV':
        print('两档均不定价')
    else:
        print('条件复核线', *(f'{floor(min(a,b)*p*10)/10:.2f}' for p in (.70,.60)))

if __name__ == '__main__':
    run()
