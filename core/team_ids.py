"""Known GW2 WvW and Guild Hall team IDs, by color.

Used only when a fight's EI WvW map data does not name the team, because
ArenaNet changes team IDs between matchups. Sources: MzFightReporter 4.5.8
ParseBot.mapTeamID(), plus 708 red and 2780 green from EI map data
(December 2026).
"""

TEAM_COLORS = {
    **dict.fromkeys((697, 705, 706, 707, 708, 882, 885, 886, 887, 2520, 2543, 2552), "red"),
    **dict.fromkeys((39, 2739, 2741, 2752, 2763, 2767, 2778, 2780), "green"),
    **dict.fromkeys((432, 433, 1277, 1282, 1283, 1989), "blue"),
}


def static_team_color(team_id):
    """Lowercase color for a known team ID, or None."""
    return TEAM_COLORS.get(team_id) if type(team_id) is int else None
