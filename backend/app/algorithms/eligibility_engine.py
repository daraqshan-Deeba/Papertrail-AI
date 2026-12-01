def evaluate(conditions: list[dict], answers: dict) -> dict:
    details = []
    for condition in conditions:
        field = condition["field"]
        value = answers.get(field)
        operator = condition["operator"]
        expected = condition.get("value")
        if value is None or value == "":
            result, evidence = "UNKNOWN", "No answer was provided."
        elif operator == "equals":
            result = "SATISFIED" if value == expected else "NOT_SATISFIED"
            evidence = f"Your answer: {value}."
        elif operator == "less_than_or_equal":
            try:
                result = "SATISFIED" if float(value) <= float(expected) else "NOT_SATISFIED"
                evidence = f"Your answer: {value}; sample threshold: {expected}."
            except (TypeError, ValueError):
                result, evidence = "UNKNOWN", "The value could not be interpreted as a number."
        elif operator == "provided":
            result, evidence = "SATISFIED", "An answer was provided; this does not verify the claim."
        else:
            result, evidence = "UNKNOWN", "This condition is not supported by the rules engine."
        details.append({"criterion": condition["label"], "result": result, "explanation": condition["explanation"], "evidence": evidence, "source": "Demonstration scheme record"})
    results = [item["result"] for item in details]
    if "NOT_SATISFIED" in results:
        overall = "NOT_ELIGIBLE_BASED_ON_AVAILABLE_INFORMATION"
    elif "UNKNOWN" in results:
        overall = "INCOMPLETE_INFORMATION"
    elif results:
        overall = "POTENTIALLY_ELIGIBLE"
    else:
        overall = "NOT_ASSESSED"
    return {"result": overall, "criteria": details, "notice": "This is an informational assessment of the available answers. It does not guarantee approval; the relevant authority makes the final decision."}
