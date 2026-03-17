import re
from skills_config import SKILL_KEYWORDS


def evaluate_skills(raw_text: str) -> tuple[dict[str, list[str]], float]:
    """
    Scan *raw_text* for skill keywords and return:
    - matched_skills: {category: [matched_keyword, ...]}
    - skill_score   : total unique matched keyword count (used as base score)
    """
    text_lower = raw_text.lower()
    matched_skills: dict[str, list[str]] = {}

    for category, keywords in SKILL_KEYWORDS.items():
        hits: list[str] = []
        for kw in keywords:
            # Use word-boundary match so "go" doesn't hit "logo"
            pattern = r"\b" + re.escape(kw.lower()) + r"\b"
            if re.search(pattern, text_lower):
                hits.append(kw)
        if hits:
            matched_skills[category] = hits

    unique_count = sum(len(v) for v in matched_skills.values())
    skill_score = float(unique_count)
    return matched_skills, skill_score
