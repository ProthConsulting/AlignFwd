"""Static assessment content: 8 governance categories, 48 statements total.

Pulled verbatim from the source Board Governance Assessment spreadsheet.
Statement ids are stable strings (not list indices) so they can be safely
used as foreign keys in the `response` table later without renumbering
risk if a statement is ever edited.

This content never changes per-organization, so it lives in code rather
than the database.
"""

RATING_SCALE = [
    (1, "Rarely"),
    (2, "Sometimes"),
    (3, "Consistently"),
    (4, "Frequently"),
    (5, "Always"),
]

CATEGORIES = [
    {
        "number": 1,
        "slug": "mission",
        "title": "Mission & Strategic Leadership",
        "statements": [
            ("mission_1", "The board regularly reviews, reaffirms, and communicates the organization's mission and vision."),
            ("mission_2", "The board has approved and actively monitors a current multi-year strategic plan."),
            ("mission_3", "Board decisions are evaluated against mission alignment before approval."),
            ("mission_4", "The board monitors progress toward strategic goals at every meeting."),
            ("mission_5", "The board scans the external environment for opportunities and threats relevant to the mission."),
            ("mission_6", "Sufficient meeting time is devoted to strategic discussion—not only operational reports."),
        ],
    },
    {
        "number": 2,
        "slug": "financial",
        "title": "Financial Stewardship & Oversight",
        "statements": [
            ("financial_1", "The board approves an annual budget aligned with the organization's strategic priorities."),
            ("financial_2", "Board members receive and review financial statements at every meeting."),
            ("financial_3", "An independent audit or financial review is completed and results are reviewed by the board."),
            ("financial_4", "The board maintains and periodically reviews an operating reserve policy."),
            ("financial_5", "Internal financial controls and financial policies are in place and regularly reviewed."),
            ("financial_6", "The board reviews and approves major financial commitments, contracts, and expenditures."),
            ("financial_7", "The board reviews the Form 990 before it is filed."),
        ],
    },
    {
        "number": 3,
        "slug": "fundraising",
        "title": "Fundraising & Resource Development",
        "statements": [
            ("fundraising_1", "100% of board members make a personal financial contribution annually at a meaningful level."),
            ("fundraising_2", "Board members actively participate in fundraising beyond personal giving."),
            ("fundraising_3", "Board members leverage their networks to identify and cultivate donor prospects."),
            ("fundraising_4", "The board has approved and regularly reviews a multi-year resource development strategy."),
            ("fundraising_5", "Board members personally thank and steward major donors and key supporters."),
            ("fundraising_6", "The board pursues diverse revenue streams to reduce single-source dependency."),
        ],
    },
    {
        "number": 4,
        "slug": "ceo_partnership",
        "title": "CEO / Executive Director Partnership",
        "statements": [
            ("ceo_partnership_1", "The board conducts a formal, structured CEO/ED performance evaluation annually."),
            ("ceo_partnership_2", "The board has adopted clear, measurable performance goals for the CEO/ED."),
            ("ceo_partnership_3", "The board supports the CEO/ED's professional development, wellbeing, and compensation."),
            ("ceo_partnership_4", "The board maintains clear boundaries between governance (strategy) and operations (management)."),
            ("ceo_partnership_5", "The board has a documented CEO/ED succession plan for emergency and planned transitions."),
            ("ceo_partnership_6", "Board-to-CEO/ED communication is unified, constructive, and respectful."),
        ],
    },
    {
        "number": 5,
        "slug": "legal_ethics",
        "title": "Governance, Legal & Ethical Oversight",
        "statements": [
            ("legal_ethics_1", "The board maintains and regularly reviews bylaws and core governance policies."),
            ("legal_ethics_2", "All board members complete annual conflict of interest disclosures."),
            ("legal_ethics_3", "The conflict of interest policy is active, enforced, and understood by all members."),
            ("legal_ethics_4", "The board ensures legal and regulatory compliance (state registrations, Form 990, etc.)."),
            ("legal_ethics_5", "Key governance policies are in place: whistleblower, document retention, gift acceptance."),
            ("legal_ethics_6", "The board consistently models and upholds a high standard of ethical conduct."),
        ],
    },
    {
        "number": 6,
        "slug": "composition",
        "title": "Board Composition, Diversity & Recruitment",
        "statements": [
            ("composition_1", "The board has the skills and expertise mix needed to govern the organization effectively."),
            ("composition_2", "The board reflects the diversity (race, gender, lived experience) of communities it serves."),
            ("composition_3", "A governance / nominating committee actively identifies and recruits new board members."),
            ("composition_4", "A structured orientation process exists for all incoming board members."),
            ("composition_5", "The board has a documented succession plan for board leadership (Chair, committee chairs)."),
            ("composition_6", "The board conducts regular skills-gap assessments to guide recruitment priorities."),
        ],
    },
    {
        "number": 7,
        "slug": "engagement",
        "title": "Board Engagement & Meeting Effectiveness",
        "statements": [
            ("engagement_1", "Board members come to meetings prepared, having reviewed all pre-meeting materials."),
            ("engagement_2", "Board meetings are productive and focused on governance and strategic matters."),
            ("engagement_3", "Healthy debate is welcomed; members feel free to raise dissenting views."),
            ("engagement_4", "Board members fulfill their committee responsibilities between meetings."),
            ("engagement_5", "Board attendance meets the organization's minimum participation threshold (e.g., 75%)."),
            ("engagement_6", "The board conducts a formal self-assessment of its governance at least every two years."),
        ],
    },
    {
        "number": 8,
        "slug": "community",
        "title": "Community Relationships & Advocacy",
        "statements": [
            ("community_1", "Board members serve as active ambassadors for the organization in the community."),
            ("community_2", "Board members can clearly articulate the organization's mission, impact, and value proposition."),
            ("community_3", "The board maintains positive relationships with key community partners and stakeholders."),
            ("community_4", "The board advocates for the organization's mission in civic, public, and policy spaces."),
            ("community_5", "The organization remains authentically accountable to the communities it serves."),
        ],
    },
]

TOTAL_CATEGORIES = len(CATEGORIES)

ROLES = {
    "board_member": {
        "label": "Board Member — Self-Assessment",
        "description": "Rate the board as a whole, then reflect on your own performance. Completed privately.",
        "tag": "Sections A + B · ~15 min",
        "singleton": False,
    },
    "board_collective": {
        "label": "Full Board — Collective Session",
        "description": "Facilitated during a meeting or retreat. The board discusses and agrees on one consensus score per statement.",
        "tag": "Group session · ~30 min",
        "singleton": True,
    },
    "ceo_ed": {
        "label": "CEO / Executive Director",
        "description": "The staff leadership view of board performance. Completed independently, shared after board scores are in.",
        "tag": "Solo · ~15 min",
        "singleton": True,
    },
}


def category_by_number(n):
    for cat in CATEGORIES:
        if cat["number"] == n:
            return cat
    return None


def statement_lookup():
    """Map statement_id -> (category_number, category_title, statement_text)."""
    lookup = {}
    for cat in CATEGORIES:
        for sid, text in cat["statements"]:
            lookup[sid] = (cat["number"], cat["title"], text)
    return lookup
