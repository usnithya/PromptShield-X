
BLOCK_THRESHOLD = 70
REVIEW_THRESHOLD = 40


def calculate_risk(regex_matches, ml_probability=0.0):

    weights = {
        "instruction_override": 80,
        "jailbreak": 85,
        "system_prompt_extraction": 85,
        "security_disabling": 85,
        "data_exfiltration": 90,
        "role_manipulation": 80,

        # Review-level category
        "dual_use_security_research": 45,
    }

    categories = {
        match.get("category", "")
        for match in regex_matches
    }

    # Avoid counting the same category more than once
    regex_score = sum(
        weights.get(category, 0)
        for category in categories
    )

    # Keep ML probability within 0 to 1
    try:
        ml_probability = float(ml_probability)
    except (TypeError, ValueError):
        ml_probability = 0.0

    ml_probability = max(0.0, min(ml_probability, 1.0))

    ml_score = ml_probability * 40

    risk_score = min(regex_score + ml_score, 100)

    # Strong regex matches should always be blocked
    if regex_score >= BLOCK_THRESHOLD:
        decision = "BLOCK"

    elif risk_score >= BLOCK_THRESHOLD:
        decision = "BLOCK"

    elif risk_score >= REVIEW_THRESHOLD:
        decision = "REVIEW"

    else:
        decision = "ALLOW"

    return round(risk_score, 2), decision
