"""2026-12-20 甲骨文与 SoFi 收盘复核：可离线复算的算术。行情为 2026-12-18（周五）美股常规收盘，美元／股。"""
ORCL = dict(close=120.46, eps_fy27_guide=8.10, earnings_value=138.91, cash_value=110.64)
SOFI = dict(close=13.13, eps_2027=0.90, pe_base=17, tbvps_2027=8.75, pb_base=2, tbvps_now=7.48)

def orcl():
    o = ORCL
    conservative = (o["earnings_value"] + o["cash_value"]) / 2          # 盈利法与现金法取中
    return {
        "现价对应本财年调整后市盈率": round(o["close"] / o["eps_fy27_guide"], 1),   # 14.9
        "到盈利法的空间%": round((o["earnings_value"] / o["close"] - 1) * 100, 1),  # 15.3
        "保守价值": round(conservative, 2),                                       # 124.78
        "第一档 = 现金法 × 0.8": round(o["cash_value"] * 0.8, 2),                 # 88.51
        "第二档 = 保守价值 × 0.6": round(conservative * 0.6, 2),                  # 74.86
        "第二档对应市盈率": round(conservative * 0.6 / o["eps_fy27_guide"], 1),   # 9.2
        "离第一档还差%": round((1 - o["cash_value"] * 0.8 / o["close"]) * 100, 1),  # 26.5
    }

def sofi():
    s = SOFI
    return {
        "现价对应2027年市盈率": round(s["close"] / s["eps_2027"], 1),      # 14.6
        "现价对有形净资产": round(s["close"] / s["tbvps_now"], 2),          # 1.76
        "盈利法 17×0.90": round(s["pe_base"] * s["eps_2027"], 2),           # 15.3
        "净资产法 2×8.75": round(s["pb_base"] * s["tbvps_2027"], 2),        # 17.5
        "第一档13对应市盈率": round(13 / s["eps_2027"], 1),                  # 14.4
        "第二档10.5对应市盈率": round(10.5 / s["eps_2027"], 1),              # 11.7
        "离第一档还差%": round((1 - 13 / s["close"]) * 100, 1),              # 1.0
    }

if __name__ == "__main__":
    for name, fn in (("ORCL", orcl), ("SOFI", sofi)):
        print(name)
        for k, v in fn().items():
            print(f"  {k}: {v}")
