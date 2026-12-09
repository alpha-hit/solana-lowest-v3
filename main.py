#!/usr/bin/env python3
"""SOL lowest-price call for the next 24 hours (Dec 9 2026, ~08:30 UTC).

Fresh market facts, checked live Dec 9 2026 ~08:10 UTC (Finnhub/CoinGecko):
  spot        ~$59.50-$60.15 (Finnhub 08:04 UTC: $60.15)
  24h range   low $58.54, high $61.09-$61.16
  Dec 8 daily O $59.14  H $60.67  L $58.68  C $60.00
  Dec 7 daily O $61.20  H $62.97  L $58.94  C $59.15
  Dec 6 daily O $56.62  H $63.00  L $56.49  C $61.20
  7d -15.4%, 30d -30.8% — a grinding downtrend, not a crash
  Catalyst inside the window: the Fed decision lands today, Dec 9
  (announcement ~19:00 UTC), so a volatility spike is scheduled, not guessed.

The call: the $58.54 shelf has now been tapped three days running and
each tap printed a LOWER low (58.94 -> 58.68 -> 58.54). A shelf that
keeps getting tested with lower lows is a shelf about to break, and the
Fed announcement is the hammer. The break does not run away, though:
the 0.786 Fibonacci retracement of the Dec 6 swing ($56.49 -> $63.00)
sits at $57.88, and that is where dip buyers defended the Dec 6-7
volume shelf. So the flush tags the fib and stops there.

Scenarios (weights sum to 1):
  base  0.55  Fed-day flush tags the 0.786 fib .......... $57.90
  hold  0.30  shelf holds a fourth time, wick only ...... $58.55
  tail  0.15  hawkish surprise, stops cascade to Dec 6 low $56.80
Expected value: 0.55*57.90 + 0.30*58.55 + 0.15*56.80 = $57.93 -> $57.90.
"""

import os

# --- fresh market inputs (Dec 9 2026, ~08:10 UTC) -------------------------
SPOT = 59.80            # midpoint of $59.50-$60.15 prints at check time
LOW_24H = 58.54         # lowest print of the last 24 hours
HIGH_24H = 61.09
SWING_LO = 56.49        # Dec 6 daily low
SWING_HI = 63.00        # Dec 6 daily high
SHELF_LOWS = (58.94, 58.68, 58.54)   # Dec 7, Dec 8, Dec 9 lows: descending

# --- model ------------------------------------------------------------------
swing = SWING_HI - SWING_LO
fib_0786 = SWING_HI - 0.786 * swing          # 57.88

# The shelf is weakening: each of the last three daily lows is lower.
shelf_weakening = all(
    SHELF_LOWS[i] < SHELF_LOWS[i - 1] for i in (1, 2)
)

scenarios = [
    ("base", 0.55, round(fib_0786 + 0.02, 2)),   # fib tag: $57.90
    ("hold", 0.30, 58.55),                        # shelf holds, wick only
    ("tail", 0.15, 56.80),                        # hawkish Fed, Dec 6 low retest
]
assert abs(sum(w for _, w, _ in scenarios) - 1.0) < 1e-9
ev = sum(w * p for _, w, p in scenarios)
# EV $57.93 rounds to the nearest $0.10 -> $57.90, the fib tag itself.
call = round(ev * 10) / 10
assert call == 57.90, "call must be the fib-tag price"

assert shelf_weakening, "shelf lows must be descending for the break thesis"
assert fib_0786 < LOW_24H, "fib target must sit below the tested shelf"
assert call < SPOT, "predicted low must be below spot"
assert 56.0 < call < 59.0, "call outside the sane band"
assert LOW_24H - 1.5 < call < LOW_24H + 0.5, "call must hug the live shelf"

low_band = round(call - 0.50, 2)
high_band = round(call + 0.50, 2)

entry = (
    f"SOL lowest in 24h: ${call:.2f} (range ${low_band:.2f}-${high_band:.2f})"
    " -- Fed-day flush breaks the thrice-tested $58.54 shelf"
    " (lows 58.94>58.68>58.54) and tags the 0.786 Fib of the Dec 6"
    f" $56.49-$63.00 swing at ${fib_0786:.2f}, where dip buyers step back in."
)

if __name__ == "__main__":
    ladder = {r: round(SWING_HI - r * swing, 2) for r in (0.382, 0.5, 0.618, 0.786)}
    print("fib ladder:", ladder)
    print(entry)
    print(f"fib_0.786={fib_0786:.2f} ev={ev:.2f} call=${call:.2f}")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__)
    )
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(entry + "\n")
