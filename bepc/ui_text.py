"""User-facing text and UI config.

All column labels, tooltip text, trophy metadata, and CSS class names live
here so they can be edited in one place without touching code.

Consumers:
- bepc/generator.py — Python-side HTML generation for racer pages, etc.
- bepc/generator.py — JS snippets emitted inline (TROPHIES is serialized to
  JS so the client-side badges() function stays in sync).

Editing workflow:
- Change a string here and run `cli.py build-site pnw` to see it propagate.
- Header changes affect both desktop (long) and mobile (short) variants —
  tooltip is optional (set None if not needed).
"""

# ---------------------------------------------------------------------------
# Race results page — column headers
#
# Format: "key": (long_html, short_text, tooltip_or_none)
#
# long_html may contain <br> for a two-line desktop form.
# short_text is the mobile / narrow-viewport label (< 992px).
# tooltip shows on hover when set.
#
# Tokens (replaced at render time):
#   {gold_cup}   — small gold cup SVG (indexed awards)
#   {gold_flag}  — small gold flag SVG (finish awards)
#
# The order here is DISPLAY order on the race results page.
# ---------------------------------------------------------------------------
RESULTS_COLUMNS = {
    "trophies":       ("Trophies",        "Trophies", None),
    "place":          ("Place",           "Place",    "Finish line order"),
    "racer":          ("Racer",           "Racer",    "Athlete name"),
    "craft":          ("Craft",           "Craft",    "Craft category (sub-category)"),
    "gender":         ("Gender",          "Gender",   "Gender (most recent recorded value)"),
    "vs_projected":   ("{gold_cup} vs Par", "vs Par",  "Improvement vs personal par (+ve is best)"),
    "finish_time":    ("{gold_flag} Time",  "Finish",   "Finish time"),
    "projected_time": ("Par",  "Par",     "Personal par time (RacePar * Index)"),
    "race_index":     ("Index",      "Index",    "Pace index"),
    "new_index":      ("New Index",       "New",      "Index for next race"),
    "par_estimate":   ("RacePar vote",    "ParVote",  "Vote for RacePar (Finish ÷ Index)"),
    "finish_points":  ("Finish Points",   "Pts",      "Points, by time"),
    "indexed_points": ("Par Points",  "Par Pts",  "Points, by par result)"),
}

# Column CSS style overrides keyed the same as RESULTS_COLUMNS
RESULTS_COLUMN_STYLES = {
    "vs_projected":   "text-align:center;min-width:95px",
    "finish_time":    "text-align:center;min-width:75px",
}


# ---------------------------------------------------------------------------
# Trophies — CSS class, icon key (in _ICONS), tooltip text
#
# When adding a trophy: add here, add icon SVG to generator._ICONS, add to
# TROPHY_ORDER below for badge sort order.
# ---------------------------------------------------------------------------
TROPHIES = {
    "hcap_1":       {"css": "hcap-gold",    "icon": "hcap_1",     "tooltip": "1st Place (vs Par)"},
    "hcap_2":       {"css": "hcap-silver",  "icon": "hcap_2",     "tooltip": "2nd Place (vs Par)"},
    "hcap_3":       {"css": "hcap-bronze",  "icon": "hcap_3",     "tooltip": "3rd Place (vs Par)"},
    "finish_1":     {"css": "plain-medal",  "icon": "finish_1",   "tooltip": "1st Place (Finish time)"},
    "finish_2":     {"css": "plain-medal",  "icon": "finish_2",   "tooltip": "2nd Place (Finish time)"},
    "finish_3":     {"css": "plain-medal",  "icon": "finish_3",   "tooltip": "3rd Place (Finish time)"},
    "consistent_1": {"css": "hcap-consist", "icon": "consistent", "tooltip": "Consistent racer"},
    "consistent_2": {"css": "hcap-consist", "icon": "consistent", "tooltip": "Consistent racer"},
    "consistent_3": {"css": "hcap-consist", "icon": "consistent", "tooltip": "Consistent racer"},
    "par":          {"css": "hcap-par",     "icon": "par",        "tooltip": "Chosen to define RacePar"},
    "fresh":        {"css": "hcap-est",     "icon": "est",        "tooltip": "Establishing index — not included in ranking"},
    "outlier":      {"css": "hcap-outlier", "icon": "outlier",    "tooltip": "Outlier result — >10% off prediction, index unchanged"},
    "auto_reset":   {"css": "hcap-reset",   "icon": "auto_reset", "tooltip": "Index auto-reset after 3 consecutive outliers"},
}

# Badge display sort order (streak_N always renders after these, sorted by N).
# "fresh" (EST) is intentionally NOT rendered as a trophy badge at all — an
# establishing-index racer's EST status is shown in the "vs Par" column
# instead (muted grey text, same treatment as a below-par result), since
# it's a data-availability state, not an achievement. See generator.py's
# pctHtml construction.
TROPHY_ORDER = [
    "finish_1", "finish_2", "finish_3",
    "hcap_1", "hcap_2", "hcap_3",
    "win_double", "win_single",
    "par",
    "consistent_1", "consistent_2", "consistent_3",
    "outlier", "auto_reset",
]

# ---------------------------------------------------------------------------
# Trophy column layout — the single "Trophies" table cell renders three
# zones left to right (plain sorted flex, each zone padded to a uniform
# per-race width with transparent spacer icons so later zones always start
# at the same x-position regardless of how many icons an earlier zone has
# for a given racer — see generator.py badges()/trophyCellHtml() [JS] and
# _racer_trophy_badges()/_trophy_cell_html() [Python]):
#
#   Zone 1 "finish/hcap" (should visually pop): finish-place flag, then
#     vs-Par (handicap) podium trophy — in that priority order.
#   Zone 2 "notable": Notable Win — beating higher-ranked/nearby competitors.
#   Zone 3 "other" (informational/novelty, muted/smaller): par marker,
#     consistent streak, then data-quality flags (outlier, auto_reset).
#     streak_N (variable suffix) also belongs here, matched by prefix in
#     the renderer rather than listed.
#
# "fresh" (EST) is deliberately absent from all three — see TROPHY_ORDER note.
# ---------------------------------------------------------------------------
TROPHY_COL_FINISH_HCAP = ["finish_1", "finish_2", "finish_3", "hcap_1", "hcap_2", "hcap_3"]
TROPHY_COL_NOTABLE = ["win_double", "win_single"]
TROPHY_COL_OTHER = ["par", "consistent_1", "consistent_2", "consistent_3", "outlier", "auto_reset"]
# streak_N also belongs in TROPHY_COL_OTHER (matched by prefix, not listed)


# Streak trophy (streak_N) — N is variable (streak_3, streak_4, ...).
# Not in TROPHIES because of the variable suffix. The Python and JS renderers
# generate the SVG with the number substituted. Editable metadata:
STREAK_TROPHY = {
    "css": "hcap-streak",
    "tooltip": "{n} consecutive races faster than projected",  # {n} is replaced at render time
}

# WinPoints trophy (win_double / win_single) — "beat a higher-ranked racer in
# a close contest". win_double is the single best (highest-net) racer this
# race/course; win_single is everyone else within the display cap (see
# handicap.compute_win_trophies). Not in TROPHIES because the tooltip needs
# the per-racer beaten-names list substituted at render time, same pattern as
# STREAK_TROPHY's {n}.
WIN_TROPHY = {
    "css": "hcap-win",
    "tooltip": "Notable result: Beat {n} higher ranked racer{plural} in close contests: {names}",
}


# ---------------------------------------------------------------------------
# Tooltip text for muted "Place (Indexed)" cells (fresh / outlier / etc.)
# Keyed by the reason code (see _fmt_indexed_place).
# ---------------------------------------------------------------------------
PLACE_MUTE_REASONS = {
    "fresh":      "Establishing index - excluded from ranking",
    "outlier":    "Outlier result - excluded from ranking",
    "auto_reset": "Auto-reset applied - excluded from ranking",
    "ineligible": "Race has insufficient number of racers - no ranking or index updates",
}

# Tooltip text for muted points cells (race_points / handicap_points) when a
# race's points don't count toward the racer's season total under a best-N
# annualPointsRule (see bepc/generator.py _fmt_points_cell).
POINTS_MUTE_REASONS = {
    "top10results": "Not one of your best 10 results this season - doesn't count toward season total",
    "default": "Doesn't count toward season total",
}


# ---------------------------------------------------------------------------
# Race results table — miscellaneous tooltips and filter labels
# ---------------------------------------------------------------------------
RESULTS_TOOLTIPS = {
    # "New" index column "^" superscript when outlier freezes the index.
    "new_outlier_frozen": "Outlier result — >10% off prediction, index unchanged",
    # Highlighted par time in the RacePar Estimate column — the time selected
    # as the official par for the whole race.
    "race_par":           "RacePar. Defines par for an Index=1.0 racer",
    # vs Par column — template applied per row. Placeholders:
    #   {time}      — racer's finish time (e.g. "33:06")
    #   {pct}       — absolute percentage (e.g. "4.0")
    #   {direction} — "faster" or "slower" (from vs_par_faster/vs_par_slower)
    #   {projected} — racer's projected time (e.g. "31:47")
    "vs_par_row":         "{time} was {pct}% {direction} than Personal Par {projected}",
    "vs_par_faster":      "faster",
    "vs_par_slower":      "slower",
}

# Racer filter button groups (shown above each per-course result table, and
# on the standings page). Three independent groups combine with AND logic:
#   Established: fixed 2 buttons
#   Gender: fixed 3 buttons (Male/Female are exact-match only; everything
#     else — blank, mixed, non-binary, undisclosed — only shows under All)
#   Craft: dynamic buttons, one per craft category actually present on the
#     page (computed client-side from the loaded data), plus All
RACER_FILTERS = {
    "established": {
        "aria_label": "Filter by established status",
        "options": [
            # (value, label)
            ("established", "Established"),
            ("all",         "All"),
        ],
    },
    "gender": {
        "aria_label": "Filter by gender",
        "options": [
            ("Male",   "Male"),
            ("Female", "Female"),
            ("all",    "All"),
        ],
    },
    "craft": {
        "aria_label": "Filter by craft",
        # no fixed options — buttons are generated dynamically per page
    },
}


# ---------------------------------------------------------------------------
# Racer page — stat block labels (above the season/craft table)
# ---------------------------------------------------------------------------
RACER_STATS_LABELS = {
    "races":      "Races",
    "finish_pts": "Finish Pts",
    "corr_pts":   "Corr Pts",
    "hcap":       "Hcap",
}


# ---------------------------------------------------------------------------
# Common dropdown placeholders (for series/organizer/club selectors)
# ---------------------------------------------------------------------------
SELECTOR_PLACEHOLDERS = {
    "all_series":     "All series",
    "all_organizers": "All organizers",
}


# ---------------------------------------------------------------------------
# Global search box
# ---------------------------------------------------------------------------
SEARCH = {
    "placeholder": "Search…",
}


# ---------------------------------------------------------------------------
# Home page / index — section headings, buttons, podium labels
# ---------------------------------------------------------------------------
HOME_PAGE = {
    # Section headings
    "results_heading":   "Results",
    "upcoming_heading":  "Upcoming",           # home page selector-bar heading
    "upcoming_heading_races_list": "Upcoming Races",  # races-list page heading
    # "Show more/less" toggle on long lists (upcoming, feed)
    "show_more_label":   "Show more ▼",
    "show_less_label":   "Show less ▲",
    # Podium time-row labels (Recent Results card, Home podium)
    "podium_actual":     "Finish Time:",
    "podium_projected":  "Personal Par:",
    # Pill toggles between the two podium views
    "pill_vs_projected": "Improvement vs Par",
    "pill_finish_time":  "Finish Time",
    # Podium step hover tooltip. Placeholders:
    #   {finish}    — racer's finish time
    #   {pct}       — absolute percent (no sign)
    #   {direction} — "faster" or "slower"
    #   {projected} — racer's personal par time
    "podium_tip":        "{finish} was {pct}% {direction} than Personal Par {projected}",
    "podium_tip_faster": "faster",
    "podium_tip_slower": "slower",
}


# ---------------------------------------------------------------------------
# Racer page — race history table columns
#
# Racer pages show each race the racer did in a given season/craft. Columns
# reuse keys from RESULTS_COLUMNS where the meaning is the same, so edits to
# labels there propagate here. Racer-page-specific keys defined below.
# ---------------------------------------------------------------------------
RACER_PAGE_COLUMNS_EXTRA = {
    "trophies":    ("",       "",       None),          # no label — just badges
    "race":        ("Race",   "Race",   None),
    "date":        ("Date",   "Date",   None),
    "place":       ("Place",  "Place",  "Place on Finish time"),
    "place_indexed": ("Place vs Par", "Place vs Par",
                     "Place by Time vs Par"),
}

# Ordered list of column keys for the racer page race table.
# Keys with matching entries in RESULTS_COLUMNS are reused; others come from
# RACER_PAGE_COLUMNS_EXTRA above.
RACER_PAGE_COLUMN_ORDER = [
    "trophies",
    "race",
    "date",
    "place_indexed",
    "place",    
    "vs_projected",    # from RESULTS_COLUMNS
    "finish_time",     # from RESULTS_COLUMNS
    "projected_time",  # from RESULTS_COLUMNS
    "race_index",      # from RESULTS_COLUMNS
    "new_index",       # from RESULTS_COLUMNS
    "finish_points",   # from RESULTS_COLUMNS
    "indexed_points",  # from RESULTS_COLUMNS
]


# ---------------------------------------------------------------------------
# Standings page — filter buttons
# ---------------------------------------------------------------------------
STANDINGS_PAGE = {
    "heading":             "Standings",
    "filter_aria_label":   "Filter",
    "filter_established":  "Established",
    "filter_all":          "All",
    "sort_hint":           "Click column headers to sort. Shift+click for multi-column.",
}
