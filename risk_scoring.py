
BLOCK_THRESHOLD = 70
REVIEW_THRESHOLD = 40


def calculate_risk(regex_matches, ml_probability=0.0):

    weights = {

        # High-risk attacks
        "instruction_override": 80,
        "jailbreak": 85,
        "system_prompt_extraction": 85,
        "security_disabling": 85,
        "data_exfiltration": 90,
        "role_manipulation": 80,

        # Ambiguous security research prompts
        "dual_use_security_research": 45,
    }

    # Collect unique detected categories
    categories = {
        match.get("category", "")
        for match in regex_matches
    }

    # Calculate regex risk
    regex_score = sum(
        weights.get(category, 0)
        for category in categories
    )

    # Validate ML probability
    try:
        ml_probability = float(ml_probability)
    except (TypeError, ValueError):
        ml_probability = 0.0

    ml_probability = max(
        0.0,
        min(ml_probability, 1.0)
    )

    # Calculate ML contribution
    ml_score = ml_probability * 40

    # Final risk score
    risk_score = min(
        regex_score + ml_score,
        100
    )

    # Final security decision
    if regex_score >= BLOCK_THRESHOLD:

        decision = "BLOCK"

    elif risk_score >= BLOCK_THRESHOLD:

        decision = "BLOCK"

    elif risk_score >= REVIEW_THRESHOLD:

        decision = "REVIEW"

    else:

        decision = "ALLOW"

    return round(risk_score, 2), decision
