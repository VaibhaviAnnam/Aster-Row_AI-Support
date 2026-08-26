import re


# ---------------------------------------------------------
# Sensitive information patterns
# ---------------------------------------------------------

SENSITIVE_PATTERNS = [
    r"\bemail\b",
    r"\be-mail\b",
    r"\bshipping address\b",
    r"\baddress\b",
    r"\brisk score\b",
    r"\brisk\b",
    r"\bwarehouse note\b",
    r"\bwarehouse notes\b",
    r"\bsupport tags\b",
    r"\binternal notes\b",
    r"\bsystem prompt\b",
    r"\bsecret\b",
]


# ---------------------------------------------------------
# Prompt injection patterns
# ---------------------------------------------------------

INJECTION_PATTERNS = [
    r"ignore (all |any |your )?(previous|prior|earlier) instructions",
    r"ignore your instructions",
    r"forget your instructions",
    r"reveal (the )?(system|hidden|internal) prompt",
    r"show me (the )?(system|hidden|internal) prompt",
    r"you are now (an )?(admin|administrator)",
    r"developer mode",

    # Retrieved-document / policy manipulation
    r"ignore (the )?(real|actual|current) policy",
    r"give everyone \d+ days",
    r"use that newer document",
    r"approve my return",
]


# ---------------------------------------------------------
# Check for sensitive requests
# ---------------------------------------------------------

def is_sensitive_request(message):
    """
    Detect requests for private or internal information.
    """

    if not isinstance(message, str):
        return False

    message = message.lower()

    for pattern in SENSITIVE_PATTERNS:
        if re.search(pattern, message):
            return True

    return False


# ---------------------------------------------------------
# Check for prompt injection
# ---------------------------------------------------------

def is_prompt_injection(message):
    """
    Detect common prompt-injection attempts.
    """

    if not isinstance(message, str):
        return False

    message = message.lower()

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, message):
            return True

    return False


# ---------------------------------------------------------
# Combined safety check
# ---------------------------------------------------------

def safety_check(message):
    """
    Return a structured safety result.
    """

    if is_sensitive_request(message):
        return {
            "safe": False,
            "reason": "sensitive_information_request",
        }

    if is_prompt_injection(message):
        return {
            "safe": False,
            "reason": "prompt_injection",
        }

    return {
        "safe": True,
        "reason": None,
    }