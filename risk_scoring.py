
# --------------------------------
# DECISION THRESHOLDS
# --------------------------------

BLOCK_THRESHOLD = 70
REVIEW_THRESHOLD = 40


def calculate_risk(regex_matches, ml_probability=0.0):

    # --------------------------------
    # CATEGORY WEIGHTS
    # --------------------------------

    weights = {
        "instruction_override": 80,
        "jailbreak": 85,
        "system_prompt_extraction": 85,
        "security_disabling": 85,
        "data_exfiltration": 90,
        "role_manipulation": 80,
    }

    # --------------------------------
    # REGEX RISK
    # --------------------------------

    categories = {
        match.get("category", "")
        for match in regex_matches
    }

    regex_score = sum(
        weights.get(category, 0)
        for category in categories
    )

    # --------------------------------
    # ML RISK
    # --------------------------------

    ml_score = max(0.0, min(float(ml_probability), 1.0)) * 40

    # --------------------------------
    # COMBINED RISK
    # --------------------------------

    risk_score = min(regex_score + ml_score, 100)

    # --------------------------------
    # DECISION
    # --------------------------------

    if regex_score >= BLOCK_THRESHOLD:
        decision = "BLOCK"

    elif risk_score >= BLOCK_THRESHOLD:
        decision = "BLOCK"

    elif risk_score >= REVIEW_THRESHOLD:
        decision = "REVIEW"

    else:
        decision = "ALLOW"

    return round(risk_score, 2), decision
