"""
enrich_csv_from_json.py
=======================
Reads all JSON files named <year>_<tourney_id>_<match_num>.json from JSON_FOLDER,
extracts match-total stats (set0), and merges them into combined_data.csv.

- Overwrites existing stat columns with the more-accurate JSON values
- Adds new match-level columns missing from the CSV

Edit the three paths at the top before running.
"""

import json
import re
import pandas as pd
from pathlib import Path

# ── Configure these paths ─────────────────────────────────────────────────────

CSV_PATH    = "match_data/combined_data.csv"
JSON_FOLDER = "match_data/json_data"
OUT_PATH    = "match_data/enriched_combined_data.csv"

# ── Helpers ───────────────────────────────────────────────────────────────────

def parse_fraction(value):
    """Parse '36/44 (82%)' -> (36, 44),  '6' -> (6, None),  '' -> (None, None)."""
    if not value or not value.strip():
        return None, None
    value = value.strip()
    m = re.match(r"(\d+)\s*/\s*(\d+)", value)
    if m:
        return int(m.group(1)), int(m.group(2))
    m2 = re.match(r"^(\d+)$", value)
    if m2:
        return int(m2.group(1)), None
    return None, None


def plain_int(value):
    try:
        return int(value.strip())
    except (ValueError, AttributeError):
        return None


def stat_by_name(stats_list, name):
    for s in stats_list:
        if s.get("name", "").strip().lower() == name.lower():
            return s
    return None


# ── Build flat column dict from set0 stats ────────────────────────────────────

def build_row_dict(stats_list, p1_is_winner=True):
    """
    Converts set0 stats into a flat {column: value} dict.
    p1_is_winner=True  -> JSON player1 maps to w_ columns, player2 to l_
    p1_is_winner=False -> swapped
    """
    pw = "w_" if p1_is_winner else "l_"
    pl = "l_" if p1_is_winner else "w_"
    out = {}

    def get(name):
        return stat_by_name(stats_list, name)

    # Simple integer stats
    for stat_name, wc, lc in [
        ("Aces",                    f"{pw}ace",           f"{pl}ace"),
        ("Double Faults",           f"{pw}df",            f"{pl}df"),
        ("Service Games Played",    f"{pw}SvGms",         f"{pl}SvGms"),
        ("Return Games Played",     f"{pw}RetGms",        f"{pl}RetGms"),
        ("Winners",                 f"{pw}winners",       f"{pl}winners"),
        ("Unforced Errors",         f"{pw}ue",            f"{pl}ue"),
        ("Serve Rating",            f"{pw}serveRating",   f"{pl}serveRating"),
        ("Return Rating",           f"{pw}returnRating",  f"{pl}returnRating"),
        ("Max Speed",               f"{pw}maxSpeed",      f"{pl}maxSpeed"),
        ("1st Serve Average Speed", f"{pw}1stSrvSpeed",   f"{pl}1stSrvSpeed"),
        ("2nd Serve Average Speed", f"{pw}2ndSrvSpeed",   f"{pl}2ndSrvSpeed"),
    ]:
        s = get(stat_name)
        if s:
            out[wc] = plain_int(s["player1"])
            out[lc] = plain_int(s["player2"])

    # "1st Serve" "44/88 (50%)" -> 1stIn=44, svpt=88
    s = get("1st Serve")
    if s:
        n1, d1 = parse_fraction(s["player1"])
        n2, d2 = parse_fraction(s["player2"])
        out[f"{pw}1stIn"] = n1;  out[f"{pw}svpt"] = d1
        out[f"{pl}1stIn"] = n2;  out[f"{pl}svpt"] = d2

    # Numerator-only fraction stats
    for stat_name, wc, lc in [
        ("1st Serve Points Won", f"{pw}1stWon", f"{pl}1stWon"),
        ("2nd Serve Points Won", f"{pw}2ndWon", f"{pl}2ndWon"),
    ]:
        s = get(stat_name)
        if s:
            out[wc] = parse_fraction(s["player1"])[0]
            out[lc] = parse_fraction(s["player2"])[0]

    # Break Points Saved: "X/Y" -> saved=X, faced=Y
    s = get("Break Points Saved")
    if s:
        n1, d1 = parse_fraction(s["player1"])
        n2, d2 = parse_fraction(s["player2"])
        out[f"{pw}bpSaved"] = n1;  out[f"{pw}bpFaced"] = d1
        out[f"{pl}bpSaved"] = n2;  out[f"{pl}bpFaced"] = d2

    # Break Points Converted (new)
    s = get("Break Points Converted")
    if s:
        n1, d1 = parse_fraction(s["player1"])
        n2, d2 = parse_fraction(s["player2"])
        out[f"{pw}bpConv"] = n1;  out[f"{pw}bpConvFaced"] = d1
        out[f"{pl}bpConv"] = n2;  out[f"{pl}bpConvFaced"] = d2

    # Total Points Won: "90/174" -> won=90, total=174 (new)
    s = get("Total Points Won")
    if s:
        n1, d1 = parse_fraction(s["player1"])
        n2, _  = parse_fraction(s["player2"])
        out[f"{pw}totalPtsWon"] = n1;  out[f"{pw}totalPts"] = d1
        out[f"{pl}totalPtsWon"] = n2

    # Service Points Won (new)
    s = get("Service Points Won")
    if s:
        out[f"{pw}svcPtsWon"] = parse_fraction(s["player1"])[0]
        out[f"{pl}svcPtsWon"] = parse_fraction(s["player2"])[0]

    # Return Points Won (new)
    s = get("Return Points Won")
    if s:
        out[f"{pw}retPtsWon"] = parse_fraction(s["player1"])[0]
        out[f"{pl}retPtsWon"] = parse_fraction(s["player2"])[0]

    # Net Points Won (new)
    s = get("Net Points Won")
    if s:
        n1, d1 = parse_fraction(s["player1"])
        n2, d2 = parse_fraction(s["player2"])
        out[f"{pw}netPtsWon"] = n1;  out[f"{pw}netPts"] = d1
        out[f"{pl}netPtsWon"] = n2;  out[f"{pl}netPts"] = d2

    # 1st Serve Return Points Won (new)
    s = get("1st Serve Return Points Won")
    if s:
        n1, d1 = parse_fraction(s["player1"])
        n2, d2 = parse_fraction(s["player2"])
        out[f"{pw}1stRetPtsWon"] = n1;  out[f"{pw}1stRetPts"] = d1
        out[f"{pl}1stRetPtsWon"] = n2;  out[f"{pl}1stRetPts"] = d2

    # 2nd Serve Return Points Won (new)
    s = get("2nd Serve Return Points Won")
    if s:
        n1, d1 = parse_fraction(s["player1"])
        n2, d2 = parse_fraction(s["player2"])
        out[f"{pw}2ndRetPtsWon"] = n1;  out[f"{pw}2ndRetPts"] = d1
        out[f"{pl}2ndRetPtsWon"] = n2;  out[f"{pl}2ndRetPts"] = d2

    return out


# ── Parse one JSON file ───────────────────────────────────────────────────────

def process_json_file(json_path):
    """
    Returns (tourney_id, match_num, player1_id, player2_id, meta, set0_stats).

    Matching strategy (tried in order):
      1. tourney_id + both player IDs  (preferred - unambiguous)
      2. tourney_id + match_num        (fallback when JSON player IDs differ from CSV)
    """
    parts = json_path.stem.split("_")
    if len(parts) != 3:
        raise ValueError(f"Unexpected filename format: {json_path.name}")
    tourney_id = f"{parts[0]}-{parts[1]}"
    match_num  = float(parts[2])

    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)

    players = data.get("players", [])
    if len(players) < 2:
        raise ValueError(f"Expected 2 players, got {len(players)}")
    p1_id = players[0].get("player1Id", "")
    p2_id = players[1].get("player1Id", "")

    meta = {
        "setsCompleted": data.get("setsCompleted"),
    }

    set0 = data.get("setStats", {}).get("set0", [])

    return tourney_id, match_num, p1_id, p2_id, meta, set0


# ── Main ──────────────────────────────────────────────────────────────────────

print(f"Loading CSV: {CSV_PATH}")
df = pd.read_csv(CSV_PATH)
# Drop all columns to the right of 'minutes'
minutes_idx = list(df.columns).index("minutes")
df = df.iloc[:, :minutes_idx + 1]
original_cols = list(df.columns)
print(f"  {len(df)} rows, {len(df.columns)} columns (trimmed to minutes)")

json_files = sorted(Path(JSON_FOLDER).glob("*.json"))
print(f"Found {len(json_files)} JSON file(s) in {JSON_FOLDER}")

# First pass: parse all files and collect new column names for pre-allocation
all_new_cols = set()
parsed = []
for jf in json_files:
    try:
        tourney_id, match_num, p1_id, p2_id, meta, set0 = process_json_file(jf)
        parsed.append((jf, tourney_id, match_num, p1_id, p2_id, meta, set0))
        all_new_cols.update(build_row_dict(set0).keys())  # orientation doesn't affect col names
        all_new_cols.update(meta.keys())
    except Exception as e:
        print(f"  [SKIP] {jf.name}: {e}")

truly_new = [c for c in sorted(all_new_cols) if c not in df.columns]
if truly_new:
    new_df = pd.DataFrame({c: pd.Series(dtype=object) for c in truly_new}, index=df.index)
    df = pd.concat([df, new_df], axis=1)

# Second pass: write values into the correct rows
matched, unmatched = 0, []

for jf, tourney_id, match_num, p1_id, p2_id, meta, set0 in parsed:
    # Strategy 1: match on tourney_id + both player IDs
    mask = (
        (df["tourney_id"] == tourney_id) &
        (
            ((df["winner_id"] == p1_id) & (df["loser_id"] == p2_id)) |
            ((df["winner_id"] == p2_id) & (df["loser_id"] == p1_id))
        )
    )
    rows = df[mask]
    matched_by = "player_ids"

    # Strategy 2: fall back to tourney_id + match_num from filename
    if len(rows) == 0:
        mask2 = (df["tourney_id"] == tourney_id) & (df["match_num"] == match_num)
        rows = df[mask2]
        matched_by = "match_num"

    if len(rows) == 0:
        unmatched.append(jf.name)
        print(f"  [NO MATCH] {jf.name} -> tourney={tourney_id}, match={match_num}, p1={p1_id}, p2={p2_id}")
        continue
    if len(rows) > 1:
        print(f"  [WARNING] {jf.name}: {len(rows)} rows matched - using first")

    idx = rows.index[0]
    # Determine orientation: check if JSON p1 matches the CSV winner
    csv_winner_id = df.at[idx, "winner_id"]
    csv_loser_id  = df.at[idx, "loser_id"]
    if csv_winner_id == p1_id:
        p1_is_winner = True
    elif csv_loser_id == p1_id:
        p1_is_winner = False
    else:
        # Player IDs don't match CSV (fallback match) - use match_num row as-is,
        # and trust the JSON player order matches the CSV winner/loser order.
        # Flag this so the user can verify if needed.
        p1_is_winner = True
        matched_by += " (ID mismatch - assuming p1=winner, verify manually)"

    col_dict = {**meta, **build_row_dict(set0, p1_is_winner=p1_is_winner)}

    for col, val in col_dict.items():
        if val is not None and col in df.columns:
            df.at[idx, col] = val

    matched += 1
    orientation = "p1=winner" if p1_is_winner else "p1=loser"
    print(f"  [OK] {jf.name} -> row {idx} ({tourney_id}, {p1_id} vs {p2_id}, {orientation}, via {matched_by})")

# Summary
new_cols = [c for c in df.columns if c not in original_cols]
print(f"\nSummary")
print(f"  Matched:     {matched}")
print(f"  Unmatched:   {len(unmatched)}")
print(f"  New columns: {len(new_cols)}")
for c in new_cols:
    print(f"    + {c}")

# ── Filter 1: drop rows with no serve speed or unforced error data at all ─────
speed_ue_cols = ["w_1stSrvSpeed", "w_2ndSrvSpeed", "l_1stSrvSpeed", "l_2ndSrvSpeed",
                 "w_ue", "l_ue"]
existing = [c for c in speed_ue_cols if c in df.columns]
before = len(df)
df = df.dropna(subset=existing, how="all")
print(f"\nFilter 1 — no JSON data:       dropped {before - len(df):>5} rows  ({len(df)} remain)")

# ── Filter 2: drop rows where any speed value is 0 (tracking failure) ─────────
speed_cols = ["w_maxSpeed", "w_1stSrvSpeed", "w_2ndSrvSpeed",
              "l_maxSpeed", "l_1stSrvSpeed", "l_2ndSrvSpeed"]
existing_speed = [c for c in speed_cols if c in df.columns]
before = len(df)
speed_zero_mask = (df[existing_speed] == 0).any(axis=1)
df = df[~speed_zero_mask]
print(f"Filter 2 — zero speed values:  dropped {before - len(df):>5} rows  ({len(df)} remain)")

# ── Filter 3: drop rows where UE is implausibly low relative to games played ──
# Floor = total_games * 0.2  (lowest observed in real data: ~0.28 UE/game)
# total_games = w_SvGms + l_SvGms (each player serves roughly half the games)
before = len(df)
if "w_SvGms" in df.columns and "l_SvGms" in df.columns         and "w_ue" in df.columns and "l_ue" in df.columns:
    total_games = df["w_SvGms"].fillna(0) + df["l_SvGms"].fillna(0)
    ue_floor = total_games * 0.2
    ue_bad = (df["w_ue"] < ue_floor) | (df["l_ue"] < ue_floor)
    df = df[~ue_bad]
print(f"Filter 3 — implausible UE (<0.2/game): dropped {before - len(df):>5} rows  ({len(df)} remain)")

df.to_csv(OUT_PATH, index=False)
print(f"Saved -> {OUT_PATH}")
print(f"  Final shape: {df.shape[0]} rows x {df.shape[1]} columns")