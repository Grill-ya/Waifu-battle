"""
Bracket visualizer — driven entirely by actual DB data.
Layout: rounds flow left→right. Each round column shows its matches.
The final winner slot is at the far right.
"""
import streamlit as st
from utils.waifu_db import (
    carica_torneo_attivo,
    carica_battaglie_torneo,
    carica_tutte_waifus,
    carica_tutti_tornei,
)

# ── Layout constants ──────────────────────────────────────────────────────────
SW   = 200   # slot width
SH   = 52    # slot height
GAP  = 40    # horizontal gap between rounds
VPAD = 20    # vertical padding between slots
PAD  = 30    # outer padding


def _clip(uid, cx, cy, r):
    return f'<clipPath id="c{uid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'


def _slot(uid, x, y, name, img_url,
          stroke="#6aab6a", dimmed=False, active=False, is_bye=False, is_tbd=False, is_final=False):
    r = 20
    cx = x + r + 4
    cy = y + SH // 2

    if is_tbd:
        fill = "#1a1a2e"
        stroke = "#333"
        return (
            f'<rect x="{x}" y="{y}" width="{SW}" height="{SH}" rx="10"'
            f' fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x+SW//2}" y="{y+SH//2+5}" fill="#555" font-size="13"'
            f' font-family="sans-serif" text-anchor="middle">TBD</text>'
        )

    if is_bye:
        return (
            f'<rect x="{x}" y="{y}" width="{SW}" height="{SH}" rx="10"'
            f' fill="#111" stroke="#333" stroke-width="1.5" stroke-dasharray="4,3"/>'
            f'<text x="{x+SW//2}" y="{y+SH//2+5}" fill="#555" font-size="13"'
            f' font-family="sans-serif" text-anchor="middle">— attesa —</text>'
        )

    fill   = "#2a2010" if is_final else "#1e1e2e"
    s_col  = "#f0c040" if is_final else ("#ff4b4b" if active else ("#444" if dimmed else stroke))
    s_w    = "3" if is_final else ("2.5" if active else "2")
    t_col  = "#f0c040" if is_final else ("#888" if dimmed else "#eee")
    f_def  = f'<filter id="gf{uid}"><feColorMatrix type="saturate" values="0"/></filter>' if dimmed else ""
    f_attr = f'filter="url(#gf{uid})"' if dimmed else ""
    overlay = f'<rect x="{x}" y="{y}" width="{SW}" height="{SH}" rx="10" fill="rgba(0,0,0,0.45)"/>' if dimmed else ""

    return (
        f'<defs>{_clip(uid, cx, cy, r)}{f_def}</defs>'
        f'<rect x="{x}" y="{y}" width="{SW}" height="{SH}" rx="10"'
        f' fill="{fill}" stroke="{s_col}" stroke-width="{s_w}"/>'
        f'<image href="{img_url}" x="{x+4}" y="{y+SH//2-r}" width="{r*2}" height="{r*2}"'
        f' clip-path="url(#c{uid})" preserveAspectRatio="xMidYMin slice" {f_attr}/>'
        f'{overlay}'
        f'<text x="{cx+r+8}" y="{y+SH//2+5}" fill="{t_col}" font-size="14"'
        f' font-family="sans-serif">{name[:16]}</text>'
    )


def _line(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#444" stroke-width="1.5"/>'


def _elbow(x1, y1, x2, y2):
    mx = (x1 + x2) // 2
    return f'<path d="M{x1},{y1} H{mx} V{y2} H{x2}" fill="none" stroke="#444" stroke-width="1.5"/>'


def mostra_bracket():
    torneo = carica_torneo_attivo()
    if not torneo:
        tornei = carica_tutti_tornei()
        torneo = tornei[0] if tornei else None
    if not torneo:
        return

    battaglie  = sorted(carica_battaglie_torneo(torneo["id"]), key=lambda b: b["id"])
    waifus_map = {w["id"]: w for w in carica_tutte_waifus()}
    active_ids = {b["id"] for b in battaglie if b["stato"] == "active"}

    if not battaglie:
        return

    # ── Group battles by round ────────────────────────────────────────────────
    rounds: dict[int, list] = {}
    for b in battaglie:
        rounds.setdefault(b["round"], []).append(b)

    max_round   = max(rounds.keys())
    bye_corrente = torneo.get("bye_corrente")

    # ── Compute layout ────────────────────────────────────────────────────────
    # Each round column: 2 slots per match (p1 + p2) + gap between matches
    def col_height(battles_in_round):
        n = len(battles_in_round)
        return n * (SH * 2 + VPAD) + (n - 1) * VPAD * 2 + PAD * 2

    max_h = max(col_height(rounds[r]) for r in rounds)
    # Add extra for bye row if present
    if bye_corrente:
        max_h += SH + VPAD * 3

    n_rounds    = max_round
    total_w     = PAD + n_rounds * (SW + GAP) + SW + PAD  # rounds + final slot
    total_h     = max(max_h, 200)

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" '
        f'width="100%" height="auto" style="background:#0e0e1a;border-radius:14px;display:block;">'
    ]

    # ── Draw each round column ────────────────────────────────────────────────
    # Store output connector points: {round: [(out_x, out_y), ...]}
    out_points: dict[int, list] = {}

    for ri, r in enumerate(sorted(rounds.keys())):
        battles_r = rounds[r]
        x = PAD + ri * (SW + GAP)

        # Distribute matches evenly in the column
        n_matches = len(battles_r)
        block_h   = SH * 2 + VPAD  # height of one match block (p1 + p2)
        total_block = n_matches * block_h + (n_matches - 1) * VPAD * 3
        y_start   = (total_h - total_block) // 2

        out_points[r] = []

        for mi, b in enumerate(battles_r):
            y_block = y_start + mi * (block_h + VPAD * 3)
            y1 = y_block
            y2 = y_block + SH + VPAD

            w1 = waifus_map.get(b["waifu1_id"])
            w2 = waifus_map.get(b["waifu2_id"])

            is_active   = b["id"] in active_ids
            v_id        = b.get("vincitore_id")
            w1_elim     = bool(v_id and v_id != b["waifu1_id"])
            w2_elim     = bool(v_id and v_id != b["waifu2_id"])
            w1_active   = is_active
            w2_active   = is_active

            uid1 = f"r{r}m{mi}p1"
            uid2 = f"r{r}m{mi}p2"

            if w1:
                svg.append(_slot(uid1, x, y1, w1["nome"], w1["immagine_url"],
                                 dimmed=w1_elim, active=w1_active))
            else:
                svg.append(_slot(uid1, x, y1, "", "", is_tbd=True))

            if w2:
                svg.append(_slot(uid2, x, y2, w2["nome"], w2["immagine_url"],
                                 dimmed=w2_elim, active=w2_active))
            else:
                svg.append(_slot(uid2, x, y2, "", "", is_tbd=True))

            # Bracket lines: vertical bar connecting p1 and p2
            bar_x  = x + SW + 8
            mid_y  = (y1 + SH // 2 + y2 + SH // 2) // 2
            svg.append(_line(x + SW, y1 + SH // 2, bar_x, y1 + SH // 2))
            svg.append(_line(x + SW, y2 + SH // 2, bar_x, y2 + SH // 2))
            svg.append(_line(bar_x, y1 + SH // 2, bar_x, y2 + SH // 2))

            out_points[r].append((bar_x, mid_y))

        # Draw bye row for current round if this is the last completed/active round
        if r == max_round and bye_corrente:
            w_bye = waifus_map.get(bye_corrente)
            if w_bye:
                y_bye = y_start + n_matches * (block_h + VPAD * 3) + VPAD
                svg.append(_slot(f"bye_{r}", x, y_bye, w_bye["nome"], w_bye["immagine_url"],
                                 stroke="#f0c040"))
                svg.append(
                    f'<text x="{x+SW//2}" y="{y_bye-6}" fill="#f0c040" font-size="11"'
                    f' font-family="sans-serif" text-anchor="middle">in attesa</text>'
                )

    # ── Connect rounds with elbow lines ──────────────────────────────────────
    for r in sorted(rounds.keys()):
        if r + 1 not in rounds:
            continue
        next_battles = rounds[r + 1]
        x_next = PAD + r * (SW + GAP)  # left edge of next round column

        for mi, (ox, oy) in enumerate(out_points[r]):
            # Find which next-round match this feeds into
            next_mi = mi // 2
            if next_mi < len(next_battles):
                nb = next_battles[next_mi]
                # Determine if this is p1 or p2 slot in next match
                n_matches_next = len(next_battles)
                block_h_next   = SH * 2 + VPAD
                total_block_next = n_matches_next * block_h_next + (n_matches_next - 1) * VPAD * 3
                y_start_next   = (total_h - total_block_next) // 2
                y_block_next   = y_start_next + next_mi * (block_h_next + VPAD * 3)
                is_p2          = (mi % 2 == 1)
                target_y       = y_block_next + (SH + VPAD + SH // 2 if is_p2 else SH // 2)
                target_x       = x_next + (SW + GAP)
                svg.append(_elbow(ox, oy, target_x, target_y))

    # ── Final winner slot ─────────────────────────────────────────────────────
    fx = PAD + max_round * (SW + GAP)
    fy = total_h // 2 - SH // 2

    # Find if tournament is completed
    final_winner_id = None
    if torneo.get("stato") == "completed":
        last_battles = rounds.get(max_round, [])
        for b in last_battles:
            if b.get("vincitore_id"):
                final_winner_id = b["vincitore_id"]

    if final_winner_id:
        w = waifus_map.get(final_winner_id)
        if w:
            svg.append(_slot("final", fx, fy, w["nome"], w["immagine_url"],
                             is_final=True))
    else:
        svg.append(_slot("final", fx, fy, "", "", is_final=True,
                         is_tbd=False, is_bye=False))
        svg.append(
            f'<rect x="{fx}" y="{fy}" width="{SW}" height="{SH}" rx="10"'
            f' fill="#2a2010" stroke="#f0c040" stroke-width="3"/>'
            f'<text x="{fx+SW//2}" y="{fy+SH//2+5}" fill="#f0c040" font-size="14"'
            f' font-family="sans-serif" text-anchor="middle" font-weight="bold">🏆 Vincitrice</text>'
        )

    # Connect last round to final
    if max_round in out_points and out_points[max_round]:
        last_out = out_points[max_round]
        if len(last_out) == 1:
            ox, oy = last_out[0]
            svg.append(_elbow(ox, oy, fx, fy + SH // 2))

    svg.append("</svg>")

    st.markdown("---")
    st.markdown(f"### Bracket — {torneo['nome']}")
    st.markdown(f'<div style="width:100%;">{"".join(svg)}</div>', unsafe_allow_html=True)
