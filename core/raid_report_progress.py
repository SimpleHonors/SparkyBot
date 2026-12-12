"""Shared Raid Report progress weights and operator-facing messages.

The bar moves only when real work is reported: a fight finished, a share of
the combiner's input read, or a step boundary passed. Each step's share of the
bar is its typical measured time (SparkyBot VM, 24 cached fights, 2026-11-20),
scaled by the number of fights, so no single step jumps the bar. The elapsed
clock in the message text never moves the bar.
"""

# Typical seconds of work. "per fight" steps scale with the selection; parse
# scales only with fights that are not already cached.
_PER_FIGHT_SECONDS = {"parse": 0.8, "collect": 0.95, "combine": 1.4}
_FIXED_SECONDS = {"plan": 0.1, "resolve": 0.3, "augment": 1.0, "polish": 2.4,
                  "view": 0.2, "evidence": 0.2, "outcomes": 0.2,
                  "analysis": 30.0, "render": 1.8, "bake": 0.2}
# Report order. "view" opens the view build; its end is "render" finishing.
_ORDER = ("plan", "parse", "collect", "resolve", "combine", "augment", "polish",
          "view", "evidence", "outcomes", "analysis", "render", "bake")
SCALE = 1000  # progress-bar range: 0.1% steps


def _clock(seconds):
    seconds = max(0, int(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


class ReportProgress:
    """Real-progress model for one report run. Pure Python; Qt-free."""

    def __init__(self, fights: int, ai_enabled: bool, now: float):
        self.fights = max(1, int(fights))
        self.ai_enabled = bool(ai_enabled)
        self.uncached = self.fights          # until "plan" reports cache hits
        self.started = now
        self.stage = "plan"
        self.stage_started = now
        self.current = 0
        self.total = 0
        self.value = 0

    def _weights(self):
        w = {}
        for stage in _ORDER:
            if stage in _PER_FIGHT_SECONDS:
                count = self.uncached if stage == "parse" else self.fights
                w[stage] = _PER_FIGHT_SECONDS[stage] * count
            elif stage == "analysis" and not self.ai_enabled:
                w[stage] = 0.0
            else:
                w[stage] = _FIXED_SECONDS[stage]
        return w

    def update(self, stage: str, current: int, total: int, now: float) -> int:
        """Record a progress event; returns the bar value (0..SCALE)."""
        if stage == "plan" and total:
            self.uncached = max(0, int(total) - int(current))
        if stage == "view" and total and current >= total:
            stage, current, total = "render", 1, 1   # view end == views built
        if stage not in _ORDER:
            return self.value
        if stage != self.stage:
            self.stage, self.stage_started = stage, now
        self.current, self.total = int(current), int(total)
        weights = self._weights()
        total_weight = sum(weights.values()) or 1.0
        before = sum(weights[s] for s in _ORDER[:_ORDER.index(stage)])
        fraction = min(1.0, current / total) if total > 0 else 0.0
        value = int(SCALE * (before + weights[stage] * fraction) / total_weight)
        self.value = max(self.value, min(value, SCALE - 1 if stage != "bake" else SCALE))
        return self.value

    def message(self, now: float) -> str:
        """Detailed step text plus the step and total elapsed clocks."""
        n, cur, tot = self.fights, self.current, self.total
        text = {
            "plan": f"Checking saved fight data for {n} fights…",
            "parse": f"Reading fight {cur} of {tot} with Elite Insights…",
            "collect": f"Preparing fight {cur} of {tot} for the combiner…",
            "resolve": "Preparing the report viewer…",
            "combine": (f"Combining stats for {n} fights with TopStats · "
                        f"{cur * 100 // tot if tot else 0}% of fight data read…"),
            "augment": "Adding the poison tab…",
            "polish": "Adding table headers, the guild icon, and the title…",
            "view": "Building enemy roles and player evidence…",
            "evidence": "Building fight outcomes…",
            "outcomes": "Gathering the combined stats…",
            "analysis": "Waiting for the AI review from your AI provider…",
            "render": "Building the Classic, Simple, and Sparky views…",
            "bake": "Saving the report…",
        }.get(self.stage, "Working…")
        return (f"{text}\nStep time {_clock(now - self.stage_started)} · "
                f"Total {_clock(now - self.started)}")


def progress_state(stage: str, current: int, total: int) -> tuple[int, str]:
    """Legacy one-shot mapping (percent, message) kept for older callers."""
    model = ReportProgress(max(1, total), False, 0.0)
    value = model.update(stage, current, total, 0.0)
    return min(99, value * 100 // SCALE), model.message(0.0).split("\n")[0]
