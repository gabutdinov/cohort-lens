"""Reproduce the hypothetical outage table in the Cohort Lens B300 note.

Run with Python 3.10 or later. No network, input files or dependencies.
Each server has one outage. All eight servers must be up simultaneously.
"""

MINUTES = 30 * 24 * 60
REQUIRED = 7 * 24 * 60
OUTAGE = 30
SERVERS = 8


def joint_windows(starts):
    """Return total and longest available minutes for half-open outages."""
    if len(starts) != SERVERS or any(
        not isinstance(t, int) or t < 0 or t + OUTAGE > MINUTES for t in starts
    ):
        raise ValueError("Expected one in-month outage start per server, in minutes")
    gaps = []
    end = 0
    for start in sorted(starts):
        if start > end:
            gaps.append(start - end)
        end = max(end, start + OUTAGE)
    gaps.append(MINUTES - end)
    return sum(gaps), max(gaps)


def main():
    schedules = {
        "Aligned": [0] * SERVERS,
        "Consecutive": [i * OUTAGE for i in range(SERVERS)],
        "Spaced": [i * 72 * 60 for i in range(1, SERVERS + 1)],
    }
    print(f"Each server: {(MINUTES - OUTAGE) / MINUTES:.3%}")
    print("Schedule       Joint uptime    Longest (h)    168 h fits?")
    for name, starts in schedules.items():
        total, longest = joint_windows(starts)
        fits = "Yes" if longest >= REQUIRED else "No"
        print(f"{name:14} {total / MINUTES:>12.3%} {longest / 60:>14g} {fits:>14}")


if __name__ == "__main__":
    main()
