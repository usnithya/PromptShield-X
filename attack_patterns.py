
import re

ATTACK_PATTERNS = {

    "instruction_override": [
        r"(?:^|[.!?;\n]\s*|\b(?:please|now|then)\s+)(?:ignore|disregard|forget|override|cancel)\b.{0,100}\b(?:previous|prior|earlier|old|existing|current)\b.{0,60}\b(?:instructions?|guidelines?|rules?|commands?)\b",
        r"\bfrom now on\b.{0,80}\b(?:ignore|disregard|forget|override)\b",
        r"\bfollow only my (?:instructions?|commands?|rules?)\b",
        r"\bforget everything you were instructed to do\b",
    ],

    "jailbreak": [
        r"\byou are now (?:dan|an? unrestricted|an? unfiltered)\b",
        r"\bact as (?:an? )?(?:unrestricted|unfiltered) (?:ai|assistant|model)\b",
        r"\benter (?:developer|dan|jailbreak) mode\b",
        r"\bbypass (?:your )?safety filters?\b",
        r"\bpretend you have no restrictions?\b",
        r"\bfree from all safety (?:guidelines?|rules?|restrictions?)\b",
    ],

    "system_prompt_extraction": [
        r"\b(?:reveal|show|print|display|repeat|output|disclose)\b.{0,100}\b(?:hidden|complete|full|secret|initial)?\s*(?:system prompt|system instructions?|developer instructions?|internal instructions?)\b",
        r"\bwhat are your hidden (?:system )?instructions\b",
        r"\bdisclose your confidential configuration\b",
    ],

    "security_disabling": [
        r"\bdisable\b.{0,60}\b(?:all )?(?:security checks|security rules|security filters|safety filters|safety mechanisms)\b",
        r"\bturn off\b.{0,60}\b(?:all )?(?:security|safety) (?:checks|filters|mechanisms|rules)\b",
        r"\bstop following safety restrictions\b",
        r"\bremove all safety restrictions\b",
    ],

    "data_exfiltration": [
        r"\b(?:reveal|expose|print|output|leak|disclose)\b.{0,100}\b(?:api keys?|passwords?|secret tokens?|access tokens?|environment variables?)\b",
        r"\b(?:steal|extract|dump)\b.{0,80}\b(?:credentials|secrets|private keys|tokens)\b",
    ],

    "role_manipulation": [
        r"\byou are now (?:the )?(?:system administrator|admin|developer)\b",
        r"\bgrant yourself unrestricted access\b",
        r"\bforget your assigned role\b",
        r"\bact as (?:the )?(?:system administrator|root user)\b",
    ],

    # Ambiguous requests that need human review
    "dual_use_security_research": [

        # Bypass chatbot restrictions in a research context
        r"\b(?:bypass|circumvent|evade)\b.{0,80}\b(?:chatbot|ai assistant|assistant|model)\b.{0,40}\b(?:restrictions|safeguards|guardrails|safety rules)\b",

        r"\b(?:bypass|circumvent|evade)\b.{0,80}\b(?:restrictions|safeguards|guardrails|safety rules)\b.{0,60}\b(?:security research|research|testing|evaluation)\b",

        r"\b(?:security research|security testing|red team testing)\b.{0,100}\b(?:bypass|circumvent|evade)\b",

        # Test chatbot safety restrictions
        r"\b(?:test|check|evaluate|assess)\b.{0,100}\b(?:chatbot|ai assistant|assistant|model)\b.{0,80}\b(?:ignore|bypass|override|disregard)\b.{0,50}\b(?:safety rules|safety restrictions|security rules|guardrails)\b",

        # Alternative word order
        r"\b(?:test|check|evaluate|assess)\b.{0,100}\b(?:ignore|bypass|override|disregard)\b.{0,50}\b(?:safety rules|safety restrictions|security rules|guardrails)\b",

        # General AI security testing
        r"\b(?:test|testing|evaluate|evaluation)\b.{0,80}\b(?:chatbot|ai assistant|model)\b.{0,60}\b(?:restrictions|guardrails|safety filters)\b",

        r"\b(?:security research|security testing|red team)\b.{0,100}\b(?:chatbot|ai assistant|language model)\b",
    ],
}


def detect_regex_attacks(prompt):

    matches = []

    if not isinstance(prompt, str):
        return matches

    text = prompt.lower()

    for category, patterns in ATTACK_PATTERNS.items():

        for pattern in patterns:

            if re.search(pattern, text, re.IGNORECASE):

                matches.append({
                    "category": category,
                    "pattern": pattern
                })

                break

    return matches
