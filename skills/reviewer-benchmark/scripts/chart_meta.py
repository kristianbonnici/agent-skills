"""Shared model/family metadata, family inference, and scoring helpers for reviewer-benchmark charts."""

from fractions import Fraction
import re

FAMILY_COLORS = {
    "Google":    "#6d28d9",
    "OpenAI":    "#18181b",
    "Moonshot":  "#0284c7",
    "Anthropic": "#d97757",
    "DeepSeek":  "#4d6bfe",
    "Z.AI":      "#0f766e",
    "MiniMax":   "#b45309",
    "Muse":      "#be185d",
    "Hy":        "#4f46e5",
    "Other":     "#71717a",
}

FAMILY_ORDER = (
    "Google",
    "OpenAI",
    "Moonshot",
    "Anthropic",
    "DeepSeek",
    "Z.AI",
    "MiniMax",
    "Muse",
    "Hy",
    "Other",
)

_FAMILY_BY_LOWER = {f.lower(): f for f in FAMILY_ORDER}

# Prefix patterns used to infer a model's family from its display base name when
# the model ID is passed via --label and not listed in MODELS.
FAMILY_PATTERNS = (
    (re.compile(r"^(?:gemini|neon|helium|hydrogen|carbon|argon)\b", re.IGNORECASE), "Google"),
    (re.compile(r"^(?:gpt(?:\b|\d)|o[1-9]\b|codex\b)", re.IGNORECASE),       "OpenAI"),
    (re.compile(r"^(?:claude|opus|sonnet|haiku|fable)\b", re.IGNORECASE),    "Anthropic"),
    (re.compile(r"^kimi\b", re.IGNORECASE),                                  "Moonshot"),
    (re.compile(r"^deepseek\b", re.IGNORECASE),                              "DeepSeek"),
    (re.compile(r"^glm(?:\b|\d)", re.IGNORECASE),                            "Z.AI"),
    (re.compile(r"^minimax\b", re.IGNORECASE),                               "MiniMax"),
    (re.compile(r"^muse\b", re.IGNORECASE),                                  "Muse"),
    (re.compile(r"^hy\d", re.IGNORECASE),                                    "Hy"),
)

# Canonical public benchmark model metadata:
#   id -> (base_name, variant_or_None, heatmap_row_label, heatmap_col_label, family)
MODELS = {
    "neon-orch":      ("Neon",                  "xhigh",  "Neon (xhigh)",                  "Neon\n(xhigh)",    "Google"),
    "neon":           ("Neon",                  "high",   "Neon (high)",                   "Neon\n(high)",     "Google"),
    "helium-xhigh":   ("Helium",                "xhigh",  "Helium (xhigh)",                "Helium\n(xhigh)",  "Google"),
    "helium-high":    ("Helium",                "high",   "Helium (high)",                 "Helium\n(high)",   "Google"),
    "hydrogen":       ("Hydrogen",              "high",   "Hydrogen",                      "Hydro-\ngen",      "Google"),
    "astra63-medium": ("GPT-6.3 Astra",         "medium", "GPT-6.3 Astra (medium)",        "Astra\n(medium)",  "OpenAI"),
    "sol-high":       ("GPT-6.2 Sol",           "high",   "GPT-6.2 Sol (high)",            "Sol\n(high)",      "OpenAI"),
    "sol-medium":     ("GPT-6.2 Sol",           "medium", "GPT-6.2 Sol (medium)",          "Sol\n(medium)",    "OpenAI"),
    "terra":          ("GPT-6.1 Terra",         "medium", "GPT-6.1 Terra",                 "GPT-6.1\nTerra",   "OpenAI"),
    "kimi31-max":     ("Kimi K3.1 Pro",         "max",    "Kimi K3.1 Pro (max)",           "Kimi Pro\n(max)",  "Moonshot"),
    "kimi31":         ("Kimi K3.1 Pro",         "high",   "Kimi K3.1 Pro (high)",          "Kimi Pro\n(high)", "Moonshot"),
    "hungerg":        ("HungerG Free",          None,     "HungerG Free",                  "HungerG\nFree",    "Other"),
    "cr-opus-high":   ("Opus 5.5 /code-review", "high",   "Opus 5.5 /code-review (high)",  "Opus CR\n(high)",  "Anthropic"),
    "opus56-xhigh":   ("Opus 5.6",              "xhigh",  "Opus 5.6 (xhigh)",              "Opus 5.6\n(xhigh)",   "Anthropic"),
    "opus56-high":    ("Opus 5.6",              "high",   "Opus 5.6 (high)",               "Opus 5.6\n(high)",    "Anthropic"),
    "sonnet56-xhigh": ("Sonnet 5.6",            "xhigh",  "Sonnet 5.6 (xhigh)",            "Sonnet 5.6\n(xhigh)", "Anthropic"),
    "sonnet56-high":  ("Sonnet 5.6",            "high",   "Sonnet 5.6 (high)",             "Sonnet 5.6\n(high)",  "Anthropic"),
    "opus":           ("Opus 5.5",              "high",   "Opus 5.5",                      "Opus\n5.5",        "Anthropic"),
    "sonnet":         ("Sonnet 5.5",            "high",   "Sonnet 5.5",                    "Sonnet\n5.5",      "Anthropic"),
    "haiku":          ("Haiku 5.5",             "high",   "Haiku 5.5",                     "Haiku\n5.5",       "Anthropic"),
    "deepseek-max":   ("DeepSeek Flash",        "max",    "DeepSeek Flash (max)",          "DeepSeek\n(max)",  "DeepSeek"),
    "deepseek":       ("DeepSeek Flash",        "high",   "DeepSeek Flash (high)",         "DeepSeek\n(high)", "DeepSeek"),
    "glm-max":        ("GLM-5.3 Flash",         "max",    "GLM-5.3 Flash (max)",           "GLM Flash\n(max)", "Z.AI"),
    "glm":            ("GLM-5.3 Flash",         "high",   "GLM-5.3 Flash (high)",          "GLM Flash\n(high)","Z.AI"),
    "glm53":          ("GLM-5.3",               "high",   "GLM-5.3",                       "GLM\n5.3",         "Z.AI"),
    "minimax":        ("MiniMax M3.1",          "high",   "MiniMax M3.1",                  "MiniMax\nM3.1",    "MiniMax"),
    "muse":           ("Muse Spark 1.3",        "high",   "Muse Spark 1.3",                "Muse\nSpark",      "Muse"),
    "hy4flash":       ("Hy4 Flash",             "high",   "Hy4 Flash",                     "Hy4\nFlash",       "Hy"),
}

# Built-in single-level default IDs whose reasoning level is omitted when the
# model appears alone, and shown when another reasoning variant joins its group.
SINGLETON_HIDE_VARIANT = frozenset({
    "hydrogen", "sol-medium", "terra", "opus", "sonnet", "haiku",
    "glm53", "minimax", "muse", "hy4flash",
})

# Active review-gate reviewers (marked with the `gate` badge on recall-chart and
# kept on the default heatmap even below the default 15% floor).
ACTIVE_GATE_MODELS = frozenset({
    "neon-orch", "helium-xhigh", "helium-high", "sol-medium", "opus56-xhigh", "opus56-high",
    "sonnet56-xhigh", "sonnet56-high", "opus", "sonnet", "haiku", "kimi31", "deepseek-max", "glm-max",
})

RECALL_MODEL_META = {
    mid: (base, var, fam, FAMILY_COLORS[fam])
    for mid, (base, var, _, _, fam) in MODELS.items()
}

HEATMAP_MODEL_META = {
    mid: (row_lbl, col_lbl, fam, FAMILY_COLORS[fam])
    for mid, (_, _, row_lbl, col_lbl, fam) in MODELS.items()
}

FAMILY_BY_BASE = {
    base: (fam, FAMILY_COLORS[fam])
    for base, _, _, _, fam in MODELS.values()
}


def split_variant(label):
    clean = " ".join(label.split())
    m = re.match(r"^(.*?)\s*\(([^()]+)\)$", clean)
    if m and m.group(1).strip():
        return m.group(1).strip(), m.group(2).strip()
    return clean, None


def canonical_family(name):
    """Resolve a user-supplied family name case-insensitively, or None if unknown."""
    return _FAMILY_BY_LOWER.get(" ".join(name.split()).lower())


def infer_family(base):
    """Infer (family, color) from a display base name via known bases or prefix rules."""
    if base in FAMILY_BY_BASE:
        return FAMILY_BY_BASE[base]
    for pattern, fam in FAMILY_PATTERNS:
        if pattern.search(base):
            return fam, FAMILY_COLORS[fam]
    return "Other", FAMILY_COLORS["Other"]


def resolve_family(mid, base, families=None):
    """Resolve (family, color) for a model ID and display base name.

    Order: explicit --family override, known MODELS entry, known base name,
    display-name prefix inference, fallback Other.
    """
    if families and mid in families:
        fam = families[mid]
        return fam, FAMILY_COLORS[fam]
    if mid in MODELS:
        fam = MODELS[mid][4]
        return fam, FAMILY_COLORS[fam]
    return infer_family(base)


def macro_score(known, blockers, n_defects, n_blockers):
    """50/50 macro recall (half blocker catch rate, half follow-up recall).

    Uses exact rational arithmetic so equal macro scores never invert tie-breakers.
    Falls back to overall recall when a set has no blockers or no follow-ups.
    """
    n_followups = n_defects - n_blockers
    k, b = Fraction(str(known)), Fraction(str(blockers))
    if n_blockers > 0 and n_followups > 0:
        blk_rate = b / n_blockers
        fu_rate = max(Fraction(0), k - b) / n_followups
        return (blk_rate + fu_rate) / 2
    if n_defects > 0:
        return k / n_defects
    return Fraction(0)
