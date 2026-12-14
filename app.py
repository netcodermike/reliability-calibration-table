from decimal import Decimal
from math import fsum


def analyze(data):
    size, entries = data["bins"], data["predictions"]
    if type(size) is not int or not 1 <= size <= 100 or not isinstance(entries, list) or not entries:
        raise ValueError("Provide 1 to 100 bins and at least one prediction")
    groups = [[] for _ in range(size)]
    for entry in entries:
        if not isinstance(entry, list) or len(entry) != 2:
            raise ValueError("Each prediction needs a probability and outcome")
        probability, outcome = entry
        if type(probability) not in (int, float) or not 0 <= probability <= 1 or type(outcome) is not int or outcome not in (0, 1):
            raise ValueError("Use probabilities in [0, 1] and integer labels 0 or 1")
        # Use the input's decimal value so an exact bin edge stays in its upper bin.
        index = min(size - 1, int(Decimal(str(probability)) * size))
        groups[index].append((probability, outcome))
    bins = []
    for i, values in enumerate(groups):
        if values:
            mean = fsum(p for p, _ in values) / len(values)
            actual = sum(y for _, y in values) / len(values)
            bins.append(dict(lower=i/size, upper=(i+1)/size, count=len(values), mean=mean, actual=actual))
    ece = fsum(item["count"] * abs(item["mean"] - item["actual"]) for item in bins) / len(entries)
    brier = fsum((p-y)**2 for p, y in entries) / len(entries)
    outcome_rate = sum(y for _, y in entries) / len(entries)
    return {"brier": round(brier, 8), "ece": round(ece, 8), "bins": bins,
            "outcomeRate": outcome_rate, "baselineBrier": round(outcome_rate * (1 - outcome_rate), 8)}

if __name__ == "__main__":
    import json
    from pathlib import Path
    import sys
    try:
        path, = sys.argv[1:]
        result = analyze(json.loads(Path(path).read_text(encoding="utf-8")))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        sys.exit(2)
