WEIGHTS = {"documents": 40, "information": 30, "validation": 20, "checklist": 10}


def readiness(required_count: int, matched_count: int, answered_count: int, information_count: int, valid_count: int, checklist_done: int, checklist_count: int) -> int:
    def ratio(numerator: int, denominator: int) -> float:
        return numerator / denominator if denominator else 1.0
    score = (
        WEIGHTS["documents"] * ratio(matched_count, required_count)
        + WEIGHTS["information"] * ratio(answered_count, information_count)
        + WEIGHTS["validation"] * ratio(valid_count, matched_count)
        + WEIGHTS["checklist"] * ratio(checklist_done, checklist_count)
    )
    return round(score)
