"""
ICP Scoring Model [KTV] — Constructor Tech / Edu-tech SIS platform
Five dimensions. Original 4 preserved exactly. Timing adds up to +20.
Total max = 120, normalized to /100 as headline ICP Score.

Dimensions:
  Technographic      30 pts  (static — from CSV/Airtable)
  Firmographic       25 pts  (static)
  Pain Points        25 pts  (static)
  Psychographic      20 pts  (static)
  Timing/Triggers    20 pts  (enriched — from Perplexity/Crunchbase web research)
  ─────────────────────────
  Raw max           120 pts → normalized to 100 for headline score
"""

from dataclasses import dataclass, field
from config import TIER_HOT, TIER_WARM, TIER_NURTURE


# ── Score container ────────────────────────────────────────────────────────────

@dataclass
class ICPScore:
    account_name: str
    raw_total: int = 0          # sum of all 5 dimensions (max 120)
    total: int = 0              # normalized to /100 — headline number for Sales

    technographic: int = 0     # /30
    firmographic:  int = 0     # /25
    pain_points:   int = 0     # /25
    psychographic: int = 0     # /20
    timing:        int = 0     # /20 — requires enrichment run

    engagement_priority: int = 0  # /10 derived
    tier: str = ""
    urgency: str = ""
    tags: list = field(default_factory=list)

    @property
    def breakdown(self) -> dict:
        return {
            "Technographic": f"{self.technographic}/30",
            "Firmographic":  f"{self.firmographic}/25",
            "Pain Points":   f"{self.pain_points}/25",
            "Psychographic": f"{self.psychographic}/20",
            "Timing":        f"{self.timing}/20",
        }

    def to_dict(self) -> dict:
        return {
            "ICP Score":           self.total,
            "Technographic":       self.technographic,
            "Firmographic":        self.firmographic,
            "Pain Points":         self.pain_points,
            "Psychographic":       self.psychographic,
            "Timing":              self.timing,
            "Engagement Priority": self.engagement_priority,
            "ICP Tier":            self.tier,
            "Urgency":             self.urgency,
            "ICP Tags":            " · ".join(self.tags),
        }


# ── Technographic (30 pts) ─────────────────────────────────────────────────────
# Canvas ecosystem member                    → +15
# Fragmented EdTech / data silos             → +10
# Manual scheduling or bash/ssh for servers  → +5

def _score_technographic(account: dict) -> tuple[int, list[str]]:
    text = _text(account)
    tags, score = [], 0

    # Prefer structured Airtable boolean over text matching
    canvas_user = account.get("canvas_user")
    if canvas_user is True:
        score += 15
        tags.append("Canvas ecosystem member")
    elif canvas_user is False:
        # Non-Canvas = displacement opportunity, detect LMS
        for lms in ["moodle", "blackboard", "d2l", "brightspace", "sakai"]:
            if lms in text:
                tags.append(f"Canvas user: No — uses {lms.title()}")
                break
        else:
            tags.append("Canvas user: No")
    else:
        # canvas_user absent (CSV source) — fall back to text
        if any(k in text for k in ["canvas", "instructure"]):
            score += 15
            tags.append("Canvas ecosystem member")
        else:
            for lms in ["moodle", "blackboard", "d2l", "brightspace", "sakai"]:
                if lms in text:
                    tags.append(f"Canvas user: No — uses {lms.title()}")
                    break

    if any(k in text for k in [
        "fragmented", "silo", "data silo", "multiple systems", "legacy", "erp", "sis",
        "disparate", "integration", "scattered", "tech stack gap"
    ]):
        score += 10
        tags.append("Fragmented EdTech / data silos")

    if any(k in text for k in [
        "manual", "bash", "ssh", "spreadsheet", "scheduling constraint",
        "manual scheduling", "338"
    ]):
        score += 5
        tags.append("Manual scheduling")

    return min(score, 30), tags


# ── Firmographic (25 pts) ──────────────────────────────────────────────────────
# Multi-campus or 338+ scheduling constraints → +10
# 10,000+ simultaneous exam capacity needed   → +10
# Research focus: Life Sci / Materials / IT Eng→ +5

def _score_firmographic(account: dict) -> tuple[int, list[str]]:
    text = _text(account)
    tags, score = [], 0

    if any(k in text for k in [
        "multi-campus", "multicampus", "multiple campus", "338",
        "scheduling constraint", "national rollout", "campuses"
    ]):
        score += 10
        tags.append("Multi-campus / scheduling complexity")

    if any(k in text for k in [
        "10,000", "10000", "20,000", "high-volume", "large-scale",
        "research powerhouse", "simultaneous exam", "capacity"
    ]):
        score += 10
        tags.append("10k+ exam capacity need")

    # Structured Constructor fit — weight by breadth: Tech+Knowledge+Capital = max 15
    constructor_fit = account.get("constructor_fit", [])
    if constructor_fit:
        fit_score = min(len(constructor_fit) * 5, 15)
        score += fit_score
        tags.append(f"Constructor fit: {' · '.join(constructor_fit)}")
    elif any(k in text for k in [
        "life sci", "life science", "materials", "engineering",
        "biomedical", "medical research", "quantum", "robotics", "technical"
    ]):
        score += 5
        fits = []
        if any(k in text for k in ["quantum", "technical", "engineering", "robotics"]): fits.append("Tech")
        if any(k in text for k in ["research", "knowledge", "academic", "science"]): fits.append("Knowledge")
        if any(k in text for k in ["executive education", "commercial", "enterprise"]): fits.append("Capital")
        if fits:
            tags.append(f"Constructor fit: {' · '.join(fits)}")

    return min(score, 25), tags


# ── Operational Pain Points (25 pts) ──────────────────────────────────────────
# Space utilisation / building expansion pressure → +10
# Two-Sigma personalisation challenge at scale    → +8
# Integrity gaps in regulated sector certification→ +7

def _score_pain_points(account: dict) -> tuple[int, list[str]]:
    text = _text(account)
    tags, score = [], 0

    if any(k in text for k in [
        "space utilisation", "space utilization", "building expansion", "room booking",
        "timetable", "room conflict", "space management", "campus expansion"
    ]):
        score += 10
        tags.append("Space utilisation pressure")

    if any(k in text for k in [
        "personalisation", "personalization", "two-sigma", "adaptive learning",
        "at scale", "ai-first", "orchestrated campus", "student experience"
    ]):
        score += 8
        tags.append("Personalisation at scale")

    # Regulatory exposure: more regulations = higher pressure = higher score
    reg_exposure = account.get("regulatory_exposure", [])
    if reg_exposure:
        reg_score = min(len(reg_exposure) * 5, 15)   # 1 reg=5, 2=10, 3+=15
        score += reg_score
        tags.append(f"{' · '.join(reg_exposure)} exposure")
    elif any(k in text for k in [
        "nis2", "bsi", "regulated", "certification", "compliance", "gdpr",
        "data governance", "security", "accreditation", "audit", "integrity"
    ]):
        score += 7
        regs = []
        if "nis2" in text: regs.append("NIS2")
        if "bsi"  in text: regs.append("BSI")
        if "gdpr" in text: regs.append("GDPR")
        tags.append(f"{' · '.join(regs)} exposure" if regs else "Regulated sector compliance gap")

    return min(score, 25), tags


# ── Psychographic (20 pts) ────────────────────────────────────────────────────
# Academic-powered enterprise mindset → +12
# Innovation Factory appetite         → +8

def _score_psychographic(account: dict) -> tuple[int, list[str]]:
    text = _text(account)
    tags, score = [], 0

    # Strong partnership = academic-enterprise bridge mindset
    partner = account.get("partner_alignment", "").lower()
    if any(k in partner for k in ["canvas official", "board of governors", "existing academic"]):
        score += 12
        tags.append("Academic-enterprise bridge mindset")
    elif any(k in text for k in [
        "research to market", "research-to-market", "tech transfer", "spin-off",
        "spinout", "bridge", "anchor institution", "digital transformation",
        "modernization", "modernisation", "strategic entry"
    ]):
        score += 12
        tags.append("Academic-enterprise bridge mindset")

    # Innovation / commercialisation appetite
    constructor_fit = account.get("constructor_fit", [])
    if "Capital" in constructor_fit:
        score += 8
        tags.append("Innovation Factory / commercialisation appetite")
    elif any(k in text for k in [
        "innovation factory", "innovation hub", "commercialisation", "commercialization",
        "pilot", "proof of concept", "orchestrated", "ai-first", "national ai",
        "startup", "incubator", "accelerator"
    ]):
        score += 8
        tags.append("Innovation Factory appetite")

    return min(score, 20), tags


# ── Timing / Event Triggers (20 pts) — requires enrichment ──────────────────
# Populated by Perplexity web research or Crunchbase. Falls back to 0
# if enrichment hasn't been run. Criteria (additive, max 20):
#
#   Active RFP / public tender                → +20  (override all)
#   Leadership change (new CIO/CDO/Rector)    → +15
#   Digital transformation announced publicly → +12
#   Budget announcement / funding event       → +10
#   Conference / event participation signal   → +8
#   Job posting: IT Director / CIO role       → +7
#   No detected timing signal                 → +0

TIMING_CRITERIA = [
    (20, ["rfp", "request for proposal", "tender", "procurement", "public tender"]),
    (15, ["new cio", "new cdo", "new rector", "new president", "new provost",
          "appointed", "new leadership", "leadership change", "cio hired"]),
    (12, ["digital transformation announced", "transformation initiative",
          "digital strategy launch", "digitisation programme", "digitalisation"]),
    (10, ["budget announcement", "new budget", "funding secured", "grant awarded",
          "fiscal year", "investment plan", "capital programme"]),
    (8,  ["conference", "summit", "keynote", "speaking slot", "edtech event",
          "higher education forum", "expo", "presenting at"]),
    (7,  ["hiring cio", "looking for cio", "open position", "it director vacancy",
          "job posting it", "seeking head of it"]),
]


def _score_timing(account: dict) -> tuple[int, list[str]]:
    """
    Reads pre-enriched timing data from account dict.
    Keys populated by enrichment pipeline:
      timing_signals: list[str]  — free-text signals from web research
      timing_score_override: int — set externally if you want manual override
    """
    override = account.get("timing_score_override")
    if override is not None:
        label = account.get("timing_label", "Manual override")
        return min(int(override), 20), [label]

    signals = account.get("timing_signals", [])
    if not signals:
        return 0, []

    combined = " ".join(signals).lower()
    best_score, best_tags = 0, []

    for pts, keywords in TIMING_CRITERIA:
        for kw in keywords:
            if kw in combined:
                if pts > best_score:
                    best_score = pts
                    best_tags = [_timing_label(pts)]
                break  # one match per tier is enough

    return min(best_score, 20), best_tags


def _timing_label(pts: int) -> str:
    labels = {
        20: "🚨 Active RFP / tender",
        15: "👤 Leadership change detected",
        12: "📢 Transformation initiative announced",
        10: "💰 Budget / funding event",
        8:  "🎤 Conference participation signal",
        7:  "📋 CIO/IT role vacancy posted",
    }
    return labels.get(pts, "Timing signal detected")


# ── Helpers ───────────────────────────────────────────────────────────────────

def _text(account: dict) -> str:
    # Excludes `focus` — researcher.py overwrites it and breaks keyword scoring.
    # `comment` and `partner_alignment` are never touched by researcher.
    return " ".join([
        account.get("name", ""),
        account.get("partner_alignment", ""),
        account.get("region", ""),
        account.get("comment", ""),
        account.get("key_stakeholder", ""),
        account.get("tech_stack_gaps", ""),  # researcher writes this — good signal
    ]).lower()


def _normalize(raw_base: int, timing: int) -> int:
    """
    Base 4 dimensions → /100 scale.
    Timing is a direct bonus on top (not diluted by /120 normalization):
      High (≥12) → +15   Medium (8-11) → +10   Low (3-7) → +5   None → 0
    """
    base = min(100, round(raw_base / 100 * 100))
    if timing >= 12:   bonus = 15
    elif timing >= 8:  bonus = 10
    elif timing >= 3:  bonus = 5
    else:              bonus = 0
    return min(100, base + bonus)


def _engagement_priority(total: int, timing: int, pain_points: int) -> int:
    """
    /10 engagement priority.
    Timing dimension is the strongest booster — a Hot account with an
    active RFP should always surface as 10/10.
    """
    base = total / 10
    if timing >= 15:  bonus = 1.5
    elif timing >= 10: bonus = 1.0
    elif timing >= 7:  bonus = 0.5
    else:              bonus = 0.0
    if pain_points >= 20: bonus += 0.3
    return min(10, round(base + bonus))


def _tier(total: int) -> str:
    if total >= TIER_HOT:     return "🔴 Hot"
    if total >= TIER_WARM:    return "🟠 Warm"
    if total >= TIER_NURTURE: return "🟡 Nurture"
    return "⚪ Monitor"


def _urgency(total: int, timing: int) -> str:
    if timing >= 15 or total >= TIER_HOT:  return "High — engage this week"
    if timing >= 10 or total >= TIER_WARM: return "Medium — engage this month"
    if total >= TIER_NURTURE:              return "Low — add to nurture sequence"
    return "Monitor — revisit in 90d"


# ── Public API ────────────────────────────────────────────────────────────────

def score_account(account: dict) -> ICPScore:
    """
    account dict keys:
      Static (CSV/Airtable): name, partner_alignment, focus, region, comment, key_stakeholder
      Enriched (optional):   timing_signals: list[str], timing_score_override: int
    """
    t_score,  t_tags  = _score_technographic(account)
    f_score,  f_tags  = _score_firmographic(account)
    p_score,  p_tags  = _score_pain_points(account)
    ps_score, ps_tags = _score_psychographic(account)
    ti_score, ti_tags = _score_timing(account)

    raw_base = t_score + f_score + p_score + ps_score
    raw      = raw_base + ti_score
    total    = _normalize(raw_base, ti_score)

    return ICPScore(
        account_name=account.get("name", ""),
        raw_total=raw,
        total=total,
        technographic=t_score,
        firmographic=f_score,
        pain_points=p_score,
        psychographic=ps_score,
        timing=ti_score,
        engagement_priority=_engagement_priority(total, ti_score, p_score),
        tier=_tier(total),
        urgency=_urgency(total, ti_score),
        tags=t_tags + f_tags + p_tags + ps_tags + ti_tags,
    )


def score_batch(accounts: list[dict]) -> list[ICPScore]:
    return sorted(
        [score_account(a) for a in accounts],
        key=lambda x: x.total,
        reverse=True,
    )
