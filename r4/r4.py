# -*- coding: utf-8 -*-
"""A股第四轮：py r4.py（算全部，写 results/results4.json）。规则和判定见《事先登记_A股第四轮.md》。
引擎沿用前三轮：engine1.py（成本、涨跌停、横截面、指数统计）、r3.py（收盘买卖的事件）。"""
import json, os
import numpy as np
import pandas as pd
import engine1 as E1
from engine1 import P, D, T, N, VALID, UNIV, CLOSE, T0, TS, idx_stats, ev_stats, xsec, xs_stats, IDX
from r3 import trades_cc
from common import ETF_SIDE, H, Q, _read, ols_alpha, nw_t, maxdd

RAW = P["raw_close"]


def below_one_first():
    prev = np.vstack([np.full(N, np.nan), pd.DataFrame(RAW).ffill().values[:-1]])
    tt, jj = np.where((RAW < 1) & (prev >= 1) & VALID); return list(zip(tt, jj))


def below_one_run(n):
    b = pd.DataFrame((RAW < 1) & VALID)
    run = b.cumsum() - b.cumsum().where(~b).ffill().fillna(0)
    tt, jj = np.where(run.values == n); return list(zip(tt, jj))


def scores():
    C = pd.DataFrame(CLOSE); A = pd.DataFrame(np.where(VALID, P["amount"], np.nan))
    ret = C.pct_change(fill_method=None).where(VALID).abs()
    il = ret / A
    return {"amihud20": il.rolling(20, min_periods=15).mean().values, "amihud60": il.rolling(60, min_periods=45).mean().values,
            "amt20": A.rolling(20, min_periods=15).mean().values}


SHARE_DN = (P["close_dn"] & UNIV).sum(1) / np.maximum(UNIV.sum(1), 1)
SHARE_UP = (P["close_up"] & UNIV).sum(1) / np.maximum(UNIV.sum(1), 1)


def event_pos(share, th, n, base):
    """base=0：信号那天收盘起持有 n 天；base=1：信号那天收盘起空仓 n 天。"""
    pos = np.full(T, float(base))
    for t in np.where(share >= th)[0]:
        pos[t:t + n] = 1.0 - base
    return pos


def overnight(side=ETF_SIDE, start=None):
    o = pd.Series(_read("sh000300", "open", pd.DatetimeIndex(P["cal_all"]))[np.searchsorted(pd.DatetimeIndex(P["cal_all"]), D)]).values
    c = IDX["sh000300"]
    r_on = np.zeros(T); r_cc = np.zeros(T)
    r_on[1:] = o[1:] / c[:-1] - 1; r_cc[1:] = c[1:] / c[:-1] - 1
    net = r_on - 2 * side
    lo = T0 + 1 if start is None else max(T0 + 1, int(np.searchsorted(D, pd.Timestamp(start))))
    a, t, b = ols_alpha(net[lo:], r_cc[lo:])
    def part(x, y):
        aa, tt, _ = ols_alpha(net[x:y], r_cc[x:y]); return float(aa * 244), float(tt)
    mtr, ttr = part(T0 + 1, TS); mva, tva = part(TS, T)
    yrs = (T - lo) / 244
    return dict(mean=float(a * 244), t=float(t), beta=float(b), mean_train=mtr, t_train=ttr, mean_val=mva, t_val=tva,
                ann=float(np.prod(1 + net[lo:]) ** (1 / yrs) - 1), idx_ann=float(np.prod(1 + r_cc[lo:]) ** (1 / yrs) - 1),
                mdd=maxdd(net[lo:]), idx_mdd=maxdd(r_cc[lo:]), exposure=1.0,
                gross_on=float(np.mean(r_on[T0 + 1:]) * 244), gross_day=float(np.mean((1 + r_cc[T0 + 1:]) / (1 + r_on[T0 + 1:]) - 1) * 244))


def main():
    R = {}

    def run(key, mk, variants):
        st = ev_stats(mk(1.0)); st["t_cost2"] = ev_stats(mk(2.0))["t"]; z = ev_stats(mk(0.0)); st["mean_cost0"], st["t_cost0"] = z["mean"], z["t"]
        st["variants"] = {k: {kk: ev_stats(f())[kk] for kk in ("mean", "t", "n")} for k, f in variants.items()}
        st["verdict"], st["criteria"] = E1.verdict(st, st["variants"], False); st["kind"] = "event"; R[key] = st
        print(key, st["verdict"], "超额 %+.3f%% t %.2f n %d" % (100 * st["mean"], st["t"], st["n"]), flush=True)

    b1 = below_one_first(); b10, b15 = below_one_run(10), below_one_run(15)
    run("D01", lambda c: trades_cc([(t, j, t + 20) for t, j in b1], c),
        {"持有 60 天": lambda: trades_cc([(t, j, t + 60) for t, j in b1]),
         "2020-03 以后": lambda: trades_cc([(t, j, t + 20) for t, j in b1 if D[t] >= pd.Timestamp("2020-03-01")])})
    run("D02", lambda c: trades_cc([(t, j, t + 20) for t, j in b10], c),
        {"连续 15 天": lambda: trades_cc([(t, j, t + 20) for t, j in b15]),
         "持有 10 天": lambda: trades_cc([(t, j, t + 10) for t, j in b10])})

    Z = scores()

    def xs(key, mk, variants):
        st = xs_stats(*mk(1.0)); st["t_cost2"] = xs_stats(*mk(2.0))["t"]; z = xs_stats(*mk(0.0)); st["mean_cost0"], st["t_cost0"] = z["mean"], z["t"]
        st["variants"] = {k: {kk: xs_stats(*f())[kk] for kk in ("mean", "t")} for k, f in variants.items()}
        st["verdict"], st["criteria"] = E1.verdict(st, st["variants"], False); st["kind"] = "xsec"; R[key] = st
        print(key, st["verdict"], "超额 %+.2f%%/年 t %.2f" % (100 * st["mean"], st["t"]), flush=True)

    xs("D03", lambda c: xsec(Z["amihud20"], 0.1, "M", False, cost=c),
       {"20%": lambda: xsec(Z["amihud20"], 0.2, "M", False), "60 天": lambda: xsec(Z["amihud60"], 0.1, "M", False),
        "每周": lambda: xsec(Z["amihud20"], 0.1, "W", False)})
    xs("D04", lambda c: xsec(Z["amt20"], 0.1, "M", True, cost=c),
       {"20%": lambda: xsec(Z["amt20"], 0.2, "M", True), "每周": lambda: xsec(Z["amt20"], 0.1, "W", True)})

    def ix(key, pos, code, variants, timing=True):
        st = idx_stats(pos, code, shift=timing); st["t_cost2"] = idx_stats(pos, code, side=2 * ETF_SIDE, shift=False)["t"]
        z = idx_stats(pos, code, side=0.0, shift=False); st["mean_cost0"], st["t_cost0"] = z["mean"], z["t"]
        st["variants"] = {k: {kk: idx_stats(*f(), shift=False)[kk] for kk in ("mean", "t")} for k, f in variants.items()}
        st["verdict"], st["criteria"] = E1.verdict(st, st["variants"], timing); st["kind"] = "index"; st["code"] = code; R[key] = st
        print(key, st["verdict"], "择时超额 %+.2f%%/年 t %.2f p %s" % (100 * st["mean"], st["t"], st.get("shift_p")), flush=True)

    hs, zz = "sh000300", "sh000852"
    ix("D05", event_pos(SHARE_DN, 0.05, 5, 0), zz, {"比例 ≥ 10%": lambda: (event_pos(SHARE_DN, 0.10, 5, 0), zz),
                                                   "持有 10 天": lambda: (event_pos(SHARE_DN, 0.05, 10, 0), zz),
                                                   "沪深300": lambda: (event_pos(SHARE_DN, 0.05, 5, 0), hs)})
    # D06：只拿隔夜
    st = overnight(); st["t_cost2"] = overnight(2 * ETF_SIDE)["t"]; z = overnight(0.0); st["mean_cost0"], st["t_cost0"] = z["mean"], z["t"]
    st["variants"] = {"不扣成本": {k: z[k] for k in ("mean", "t")}, "2016 年以后": {k: overnight(start="2016-01-01")[k] for k in ("mean", "t")}}
    crit_var = {k: v for k, v in st["variants"].items() if k != "不扣成本"}
    st["verdict"], st["criteria"] = E1.verdict(st, crit_var, False); st["kind"] = "index"; st["code"] = hs; st["shift_p_na"] = True
    R["D06"] = st; print("D06", st["verdict"], "超额 %+.2f%%/年 t %.2f（隔夜毛收益 %+.2f%%/年，日内 %+.2f%%/年）" % (100 * st["mean"], st["t"], 100 * st["gross_on"], 100 * st["gross_day"]), flush=True)
    ix("D07", event_pos(SHARE_UP, 0.05, 5, 1), zz, {"比例 ≥ 10%": lambda: (event_pos(SHARE_UP, 0.10, 5, 1), zz),
                                                   "空仓 10 天": lambda: (event_pos(SHARE_UP, 0.05, 10, 1), zz),
                                                   "沪深300": lambda: (event_pos(SHARE_UP, 0.05, 5, 1), hs)})
    ix("D08", event_pos(SHARE_DN, 0.05, 5, 1), zz, {"比例 ≥ 10%": lambda: (event_pos(SHARE_DN, 0.10, 5, 1), zz),
                                                   "空仓 10 天": lambda: (event_pos(SHARE_DN, 0.05, 10, 1), zz),
                                                   "沪深300": lambda: (event_pos(SHARE_DN, 0.05, 5, 1), hs)})
    os.makedirs(os.path.join(H, "results"), exist_ok=True)
    json.dump(R, open(os.path.join(H, "results", "results4.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1,
              default=lambda o: bool(o) if isinstance(o, np.bool_) else float(o))


if __name__ == "__main__":
    main()
