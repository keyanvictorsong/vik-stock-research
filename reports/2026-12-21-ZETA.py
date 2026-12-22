"""2026-12-21 Zeta Global（ZETA）首次覆盖：可离线复算的算术。行情为 2026-12-21（周一）美股常规收盘，美元／股。
FY2027 数字是公司 2026-12-02 8-K 给出的指引（含 Tealium）；股本和 2027 年 SBC 是假设，见报告第 3 节。"""
CLOSE = 38.80
SHARES_M = 282                       # 假设：265.68M + Tealium 新股约 10M + 未归属约 6M
NET_DEBT_M = 0                       # 推测：Tealium 现金对价付完后约为零
FY27 = dict(revenue=2390, ebitda=565, fcf=371, eps_adj=1.37, eps_gaap=0.44)   # 百万美元 / 美元每股
SBC27 = 210                          # 假设：前三季 155.1 年化约 207
R = 0.10                             # 折现率
SCENARIOS = {                        # 2028–2031 收入增速、2031 年所有者现金流利润率、2031 年末倍数
    "熊市": ([0.12, 0.10, 0.09, 0.08], 0.11, 15),
    "基础": ([0.18, 0.16, 0.14, 0.12], 0.15, 20),
    "乐观": ([0.25, 0.22, 0.20, 0.18], 0.20, 25),
}


def dcf(growth, margin_2031, multiple):
    """所有者现金流 = FCF − SBC。2027 为第 0 年，利润率从 2027 的水平线性升到 2031，2031 年末按倍数收尾。"""
    owner27 = FY27["fcf"] - SBC27
    m0 = owner27 / FY27["revenue"]
    revenue, pv = FY27["revenue"], owner27
    for year, g in enumerate(growth, start=1):
        revenue *= 1 + g
        pv += revenue * (m0 + (margin_2031 - m0) * year / 4) / (1 + R) ** year
    ev = pv + revenue * margin_2031 * multiple / (1 + R) ** 4
    return round(revenue), round(ev), round((ev - NET_DEBT_M) / SHARES_M, 1)


def multiples():
    mcap = SHARES_M * CLOSE
    ev = mcap + NET_DEBT_M
    return {
        "摊薄市值（百万）": round(mcap),                                            # 10942
        "调整后市盈率 FY27": round(CLOSE / FY27["eps_adj"], 1),                      # 28.3
        "GAAP 市盈率 FY27": round(CLOSE / FY27["eps_gaap"]),                         # 88
        "EV/收入 FY27": round(ev / FY27["revenue"], 1),                              # 4.6
        "EV/EBITDA FY27": round(ev / FY27["ebitda"], 1),                             # 19.4
        "EV/(EBITDA−SBC) FY27": round(ev / (FY27["ebitda"] - SBC27), 1),             # 30.8
        "EV/FCF FY27": round(ev / FY27["fcf"], 1),                                   # 29.5
        "扣 SBC 所有者现金流收益率%": round((FY27["fcf"] - SBC27) / mcap * 100, 1),  # 1.5
        "倍数法 15–22 倍 EBITDA 每股": (round(15 * FY27["ebitda"] / SHARES_M, 1),
                                       round(22 * FY27["ebitda"] / SHARES_M, 1)),     # 30.1–44.1
        "15 倍 (EBITDA−SBC) 每股": round(15 * (FY27["ebitda"] - SBC27) / SHARES_M, 1),  # 18.9
    }


def tiers(base=35, conservative=24):
    return {
        "第一档 28 ≈ 基础价值 × 0.8": round(base * 0.8, 1),                         # 28.0
        "第一档对应调整后市盈率": round(28 / FY27["eps_adj"], 1),                    # 20.4
        "第二档 22 对应调整后市盈率": round(22 / FY27["eps_adj"], 1),                # 16.1
        "第三档 16 ≈ 保守价值 × 0.65": round(conservative * 0.65, 1),               # 15.6
        "现价高于基础价值%": round((CLOSE / base - 1) * 100, 1),                     # 10.9
        "离第一档还差%": round((1 - 28 / CLOSE) * 100, 1),                           # 27.8
    }


if __name__ == "__main__":
    for name, args in SCENARIOS.items():
        print(name, "2031 收入、企业价值（百万）、每股：", dcf(*args))   # 熊 17.6 / 基础 35.6 / 乐观 69.9
    for block in (multiples(), tiers()):
        for k, v in block.items():
            print(f"  {k}: {v}")
