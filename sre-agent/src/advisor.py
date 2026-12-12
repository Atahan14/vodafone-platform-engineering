import json
from llm import generate, MODEL
from guardrails import sanitize, validate, ACTIONS

def advise(findings):
    facts = sanitize(findings)

    if not facts:
        return {
            "status": "NO_INCIDENT",
            "llm_called": False
        }

    prompt = (
        "You are a read-only SRE advisor. "
        "Select one observed incident category. "
        "Return JSON with exactly category and action. "
        "Allowed category-action mapping: "
        + json.dumps(ACTIONS)
        + ". Observed incident counts: "
        + json.dumps(facts)
    )

    try:
        result = validate(generate(prompt), facts)
        return {
            "status": "REVIEW_REQUIRED",
            "model": MODEL,
            "llm_called": True,
            "recommendation": result
        }
    except Exception as exc:
        return {
            "status": "HUMAN_HANDOVER",
            "error_type": type(exc).__name__,
            "automatic_remediation": False,
            "approval_required": True
        }
