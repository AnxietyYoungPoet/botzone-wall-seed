"""Check where the wall of a finished Botzone match came from.

usage: g++ -O2 -std=c++17 wall.cpp -o wall
       python3 check_match.py MATCH_ID [MATCH_ID ...]
"""
import datetime as dt
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

CST = dt.timezone(dt.timedelta(hours=8))
WALL = Path(__file__).with_name("wall")


def initdata(match):
    page = urllib.request.urlopen(f"https://www.botzone.org.cn/match/{match}", timeout=60).read().decode("utf-8", "replace")
    return json.loads(json.loads(re.search(r"\binitdata = (.*);", page)[1]))


for match in sys.argv[1:]:
    d = initdata(match)
    seed, tiles = d["srand"], d["walltiles"].split()
    wind, *rebuilt = subprocess.run([WALL, str(seed)], capture_output=True, text=True, check=True).stdout.split()
    same = rebuilt == tiles and int(wind) == d["quan"]
    if not same:
        print(match, "牌墙和种子对不上：牌墙由开局的人指定")
    elif isinstance(seed, int) and abs(int(match[:8], 16) - seed) > 3600:  # a match id starts with its creation time
        print(match, f"136 张牌全部一致，但种子 {seed} 不是开局时间：种子由开局的人指定")
    elif isinstance(seed, int):
        print(match, f"136 张牌全部一致，种子 {seed} 就是北京时间 {dt.datetime.fromtimestamp(seed, CST):%Y-%m-%d %H:%M:%S}")
    else:
        print(match, "136 张牌全部一致，种子是 256 位随机数")
