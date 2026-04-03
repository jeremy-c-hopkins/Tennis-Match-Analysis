"""
Tennis Set Binomial Tree
========================
Builds and visualizes all possible score paths through a tennis set.
- Nodes represent game scores (server_games, receiver_games)
- Two branches from each node:
    HOLD  → server wins the service game  (score depends on who's serving)
    BREAK → receiver wins the service game
- The set ends when someone reaches 6 games (with a 2-game lead) or at 6-6 (tiebreak).
- At 6-6 a single TIEBREAK node terminates both branches.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
from collections import defaultdict

# ── Tennis logic ────────────────────────────────────────────────────────────

def is_set_over(a, b):
    """Return True if the set has a winner."""
    if (a >= 6 or b >= 6) and abs(a - b) >= 2:
        return True
    if a == 7 or b == 7:          # tiebreak win
        return True
    return False

def is_tiebreak(a, b):
    return a == 6 and b == 6

def set_winner(a, b):
    if a > b:
        return "P1"
    return "P2"

def who_serves(games_played):
    """
    Service alternates each game.
    Player 1 serves games 0, 2, 4, … (even-numbered games, 0-indexed).
    """
    return "P1" if games_played % 2 == 0 else "P2"

def next_scores(a, b):
    """
    Given score (a, b) return a list of (new_a, new_b, label, outcome) tuples.
    outcome: 'hold' | 'break' | 'tiebreak_win_p1' | 'tiebreak_win_p2'
    """
    if is_set_over(a, b) or is_tiebreak(a, b):
        return []

    games_played = a + b
    server = who_serves(games_played)

    results = []

    if server == "P1":
        # P1 holds → P1 wins the game
        results.append((a + 1, b, "HOLD (P1 srv)", "hold"))
        # P1 broken → P2 wins the game
        results.append((a, b + 1, "BREAK (P1 srv)", "break"))
    else:
        # P2 holds → P2 wins the game
        results.append((a, b + 1, "HOLD (P2 srv)", "hold"))
        # P2 broken → P1 wins the game
        results.append((a + 1, b, "BREAK (P2 srv)", "break"))

    return results

# ── Build the full tree (BFS) ────────────────────────────────────────────────

def build_tree(start=(0, 0)):
    """
    Returns:
      nodes  – dict  node_id -> { score, depth, terminal, tiebreak, winner }
      edges  – list of (parent_id, child_id, label, outcome)
    """
    nodes = {}
    edges = []
    queue = [(start, 0)]
    visited_scores_at_depth = {}   # score -> node_id (scores CAN repeat at same depth)
    node_counter = [0]

    def make_node(score, depth):
        nid = node_counter[0]
        node_counter[0] += 1
        a, b = score
        terminal = is_set_over(a, b)
        tb = is_tiebreak(a, b)
        winner = set_winner(a, b) if terminal else None
        nodes[nid] = dict(score=score, depth=depth,
                          terminal=terminal, tiebreak=tb, winner=winner)
        return nid

    root_id = make_node(start, 0)
    queue = [(start, root_id, 0)]

    # node_map: (score, depth) → node_id  — we allow shared tiebreak node
    node_map = {(start, 0): root_id}

    while queue:
        score, nid, depth = queue.pop(0)

        if is_tiebreak(*score):
            # Add two tiebreak outcome children
            for tb_winner, label in [("P1", "TB: P1 wins"), ("P2", "TB: P2 wins")]:
                child_score = (7, 6) if tb_winner == "P1" else (6, 7)
                key = (child_score, depth + 1)
                if key not in node_map:
                    cid = make_node(child_score, depth + 1)
                    node_map[key] = cid
                    queue.append((child_score, cid, depth + 1))
                else:
                    cid = node_map[key]
                edges.append((nid, cid, label, "tiebreak"))
            continue

        if is_set_over(*score):
            continue

        for (na, nb, lbl, outcome) in next_scores(*score):
            new_score = (na, nb)
            key = (new_score, depth + 1)
            if key not in node_map:
                cid = make_node(new_score, depth + 1)
                node_map[key] = cid
                queue.append((new_score, cid, depth + 1))
            else:
                cid = node_map[key]
            edges.append((nid, cid, lbl, outcome))

    return nodes, edges

# ── Layout ───────────────────────────────────────────────────────────────────

def assign_positions(nodes, edges):
    """
    X  = depth (game number)
    Y  = score difference (a - b), spread so nodes don't overlap.
    Nodes at the same (depth, score) share a position.
    """
    from collections import defaultdict

    depth_score_to_pos = {}
    depth_counts = defaultdict(list)

    # Group nodes by depth
    by_depth = defaultdict(list)
    for nid, nd in nodes.items():
        by_depth[nd["depth"]].append(nid)

    pos = {}
    for depth, nids in sorted(by_depth.items()):
        # sort by score for consistent y placement
        nids_sorted = sorted(nids, key=lambda n: nodes[n]["score"])
        n = len(nids_sorted)
        ys = np.linspace(-(n - 1) / 2, (n - 1) / 2, n) * 1.4
        for nid, y in zip(nids_sorted, ys):
            pos[nid] = (depth * 3.2, y)

    return pos

# ── Draw ─────────────────────────────────────────────────────────────────────

def draw_tree(nodes, edges, pos):
    fig_w = max(22, len(set(nd["depth"] for nd in nodes.values())) * 3.5)
    fig, ax = plt.subplots(figsize=(fig_w, 14))
    ax.set_facecolor("#0a1628")
    fig.patch.set_facecolor("#0a1628")

    # ── draw edges first ──
    for (pid, cid, lbl, outcome) in edges:
        x0, y0 = pos[pid]
        x1, y1 = pos[cid]

        if outcome == "hold":
            color, ls = "#4ade80", "-"
        elif outcome == "break":
            color, ls = "#f97316", "--"
        else:
            color, ls = "#a78bfa", ":"

        ax.annotate("",
                    xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>",
                                   color=color, lw=1.6,
                                   linestyle=ls,
                                   connectionstyle="arc3,rad=0.0"))

        # edge label
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ax.text(mx, my, lbl, fontsize=5.5, color=color,
                ha="center", va="center",
                bbox=dict(fc="#0a1628", ec="none", pad=1.2))

    # ── draw nodes ──
    for nid, nd in nodes.items():
        x, y = pos[nid]
        a, b = nd["score"]
        score_str = f"{a}–{b}"

        if nd["tiebreak"]:
            fc, ec, tc = "#7c3aed", "#a78bfa", "#e9d5ff"
            label = "TIE\nBREAK"
        elif nd["terminal"]:
            if nd["winner"] == "P1":
                fc, ec, tc = "#166534", "#4ade80", "#dcfce7"
            else:
                fc, ec, tc = "#7f1d1d", "#f87171", "#fee2e2"
            label = f"{score_str}\n{'P1 wins' if nd['winner']=='P1' else 'P2 wins'}"
        elif a == 0 and b == 0:
            fc, ec, tc = "#1e3a5f", "#60a5fa", "#bfdbfe"
            label = f"{score_str}\nSTART"
        else:
            fc, ec, tc = "#1e293b", "#94a3b8", "#e2e8f0"
            label = score_str

        srv = who_serves(a + b)
        if not nd["terminal"] and not nd["tiebreak"]:
            srv_marker = "▶P1" if srv == "P1" else "▶P2"
            label += f"\n{srv_marker} serves"

        box = FancyBboxPatch((x - 0.55, y - 0.38), 1.10, 0.76,
                              boxstyle="round,pad=0.06",
                              fc=fc, ec=ec, lw=1.5, zorder=3)
        ax.add_patch(box)
        ax.text(x, y, label, fontsize=6.5, color=tc,
                ha="center", va="center", zorder=4,
                fontfamily="monospace",
                multialignment="center")

    # ── depth labels (game number) ──
    max_depth = max(nd["depth"] for nd in nodes.values())
    for d in range(max_depth + 1):
        xs = [pos[nid][0] for nid, nd in nodes.items() if nd["depth"] == d]
        if xs:
            ax.text(xs[0], ax.get_ylim()[0] if ax.get_ylim()[0] != 0 else -5.5,
                    f"Game {d}", fontsize=7, color="#64748b",
                    ha="center", va="top")

    # ── legend ──
    legend_elements = [
        mpatches.Patch(fc="#1e293b", ec="#4ade80", lw=1.5, label="Hold serve"),
        mpatches.Patch(fc="#1e293b", ec="#f97316", lw=1.5, label="Break serve"),
        mpatches.Patch(fc="#7c3aed", ec="#a78bfa", lw=1.5, label="Tiebreak"),
        mpatches.Patch(fc="#166534", ec="#4ade80", lw=1.5, label="P1 wins set"),
        mpatches.Patch(fc="#7f1d1d", ec="#f87171", lw=1.5, label="P2 wins set"),
    ]
    ax.legend(handles=legend_elements, loc="upper left",
              facecolor="#0f172a", edgecolor="#334155",
              labelcolor="white", fontsize=8, framealpha=0.9)

    ax.set_title("Tennis Set — Binomial Outcome Tree",
                 fontsize=16, color="white", pad=16,
                 fontfamily="monospace", fontweight="bold")
    ax.axis("off")

    # auto-fit axes
    all_x = [p[0] for p in pos.values()]
    all_y = [p[1] for p in pos.values()]
    pad_x, pad_y = 1.5, 1.0
    ax.set_xlim(min(all_x) - pad_x, max(all_x) + pad_x)
    ax.set_ylim(min(all_y) - pad_y - 0.8, max(all_y) + pad_y)

    plt.tight_layout()
    out_path = "tennis_binomial_tree.png"
    plt.savefig(out_path, dpi=160, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    print(f"Saved → {out_path}")
    return out_path

# ── Text summary ─────────────────────────────────────────────────────────────

def print_summary(nodes, edges):
    print("\n" + "=" * 60)
    print("  TENNIS SET BINOMIAL TREE — SUMMARY")
    print("=" * 60)
    print(f"  Total nodes (unique score×depth): {len(nodes)}")
    print(f"  Total edges (game outcomes):      {len(edges)}")

    terminal = [nd for nd in nodes.values() if nd["terminal"]]
    tiebreaks = [nd for nd in nodes.values() if nd["tiebreak"]]
    p1_wins = sum(1 for nd in terminal if nd["winner"] == "P1")
    p2_wins = sum(1 for nd in terminal if nd["winner"] == "P2")

    print(f"\n  Terminal set results:")
    print(f"    P1 wins set:  {p1_wins} paths")
    print(f"    P2 wins set:  {p2_wins} paths")
    print(f"    Tiebreak nodes: {len(tiebreaks)}")

    print(f"\n  Deepest node depth: "
          f"{max(nd['depth'] for nd in nodes.values())} games")

    hold_edges  = [e for e in edges if e[3] == "hold"]
    break_edges = [e for e in edges if e[3] == "break"]
    print(f"\n  Hold edges:  {len(hold_edges)}")
    print(f"  Break edges: {len(break_edges)}")
    print("=" * 60 + "\n")

# ── Main ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Building tennis set binomial tree...")
    nodes, edges = build_tree()
    print_summary(nodes, edges)

    pos = assign_positions(nodes, edges)
    out = draw_tree(nodes, edges, pos)
    print(f"\nDone! Image saved to:\n  {out}")