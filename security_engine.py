from attack_patterns import detect_regex_attacks
from risk_scoring import calculate_risk
from detector import predict_prompt


def analyze_prompt(prompt):

    # 1. ML + context check (educational / mixed / attack / none)
    ml_result = predict_prompt(prompt)
    ml_probability = ml_result["malicious_probability"]

    # 2. Detect attacks using Regex
    regex_matches = detect_regex_attacks(prompt)

    # 3. Calculate risk using Regex + ML probability
    risk_score, decision = calculate_risk(
        regex_matches,
        ml_probability
    )

    # 4. Extract unique attack categories
    categories = list(
        set(
            match["category"]
            for match in regex_matches
        )
    )

    # 5. Return complete security result
    return {
        "prompt": prompt,
        "context": ml_result["context"],
        "reason": ml_result["reason"],
        "regex_matches": regex_matches,
        "categories": categories,
        "ml_probability": ml_result["ml_probability"],
        "risk_score": risk_score,
        "decision": decision
    }