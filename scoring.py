"""Pure scoring functions — no Flask, no DB imports.

Scoring is deliberately "mean of means", not a pooled mean of every rating:

- category_average(): mean of a respondent's answered ratings within one
  category. Blank/unanswered statements are excluded, never treated as 0.
- overall_average(): mean of the 8 category averages, NOT a pooled mean of
  all 48 ratings — categories have 5-7 statements each, so pooling would
  silently overweight categories with more statements.
- combined_average(): mean of exactly the 3 instrument averages (Self,
  Collective, CEO/ED), equal weight per instrument regardless of how many
  board members contributed to "Self" — otherwise 8 board members would
  swamp the single Collective and single CEO/ED number 8:1:1.

Band boundaries are compared against the raw float, before any display
rounding, so a score never gets pushed into the wrong band by rounding
first.
"""

import content

BANDS = [
    (4.5, 5.0, "outstanding", "Outstanding"),
    (3.5, 4.4999, "strong", "Strong"),
    (2.5, 3.4999, "developing", "Developing"),
    (1.5, 2.4999, "needs", "Needs Improvement"),
    (1.0, 1.4999, "critical", "Critical Gap"),
]


def band_for_score(score):
    """Return (css_slug, label) for a raw float score, or (None, None)."""
    if score is None:
        return (None, "—")
    for low, high, slug, label in BANDS:
        if low <= score <= high:
            return (slug, label)
    if score > 5.0:
        return (BANDS[0][2], BANDS[0][3])
    return (BANDS[-1][2], BANDS[-1][3])


def category_average(ratings_by_statement, category):
    """ratings_by_statement: dict of {statement_id: int rating (1-5)}.
    Returns a float or None if nothing in this category was answered.
    """
    values = [
        ratings_by_statement[sid]
        for sid, _text in category["statements"]
        if sid in ratings_by_statement and ratings_by_statement[sid] is not None
    ]
    if not values:
        return None
    return sum(values) / len(values)


def all_category_averages(ratings_by_statement):
    """Returns list of (category, average_or_none) for all 8 categories, in order."""
    return [
        (cat, category_average(ratings_by_statement, cat))
        for cat in content.CATEGORIES
    ]


def overall_average(ratings_by_statement):
    """Mean of the 8 category averages, skipping categories with no answers."""
    averages = [avg for _cat, avg in all_category_averages(ratings_by_statement) if avg is not None]
    if not averages:
        return None
    return sum(averages) / len(averages)


def combined_average(*instrument_averages):
    """Equal-weight mean of however many instrument averages are present
    (some may be None if that instrument hasn't submitted yet)."""
    present = [a for a in instrument_averages if a is not None]
    if not present:
        return None
    return sum(present) / len(present)
