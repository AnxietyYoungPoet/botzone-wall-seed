"""Recompute the tables of the article from data/csm_seats.csv."""
import csv
import statistics as st
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).parents[1] / "data/csm_seats.csv")))
rows = [r for r in rows if r["csm_not_running"] == "0"]  # two games on 10-22 where csm threw back every tile it drew


def stats(sel):
    n = len(sel)
    deal = sum(r["result"] == "deal_in" for r in sel)
    win = sum(r["result"] in ("win", "self_draw") for r in sel)
    think = [int(r["first_draw_ms"]) for r in sel if r["first_draw_ms"]]
    return dict(games=len({r["match"] for r in sel}), seats=n, deal_in=deal, risky=sum(int(r["risky_turns"]) for r in sel),
                risky_deal=sum(int(r["risky_deal_in"]) for r in sel), random=sum(float(r["random_deal_in"]) for r in sel), deal_rate=deal / n, win_rate=win / n, score=sum(float(r["score"]) for r in sel) / n, think=st.median(think) / 1000 if think else None)


def show(name, s):
    think = f"  首次摸牌 {s['think']:.2f} 秒" if s["think"] else ""
    print(f"{name}  {s['games']} 局 {s['seats']} 座次  放铳 {s['deal_in']} ({s['deal_rate']:.1%})  手里有点炮牌 {s['risky']} 次打出 {s['risky_deal']} 次，随便打约 {s['random']:.0f} 次  胡牌 {s['win_rate']:.1%}  每局 {s['score']:+.2f}{think}")


WALLS = {"time_seed": "时间种子", "set_wall": "指定牌墙", "new_random": "新随机种子"}
GROUPS = {"v0 到 v6": (0, 6), "v7 到 v9": (7, 9), "v11": (10, 11), "v12": (12, 12), "v13": (13, 13)}
csm = [r for r in rows if r["player"] == "csm"]
v13_tables = {r["match"] for r in csm if r["version"] == "13"}

if __name__ == "__main__":
    print("csm v13，按牌墙来历")
    for wall, name in WALLS.items():
        show(name, stats([r for r in csm if r["version"] == "13" and r["wall"] == wall]))
    print("\n和 v13 同桌的其他玩家")
    for wall, name in WALLS.items():
        show(name, stats([r for r in rows if r["player"] == "other" and r["wall"] == wall and r["match"] in v13_tables]))
    print("\n时间种子对局，按 csm 版本")
    for name, (a, b) in GROUPS.items():
        show(name, stats([r for r in csm if r["wall"] == "time_seed" and a <= int(r["version"]) <= b]))
