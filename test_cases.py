import json
import sys
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")


def doc(id, text):
    return {"id": id, "text": text}


policy = doc("D1", "FINAL Nexa policy: CGPA >= 7.0 and zero active backlogs required.")
cgpa = doc("D3", "Official transcript: Asha has CGPA 7.2.")
clear = doc("D5", "Official registrar record: Asha has zero active backlogs.")
question = "Does Asha qualify for Nexa?"

cases = [
    ("eligible", [policy, doc("D2", "DRAFT Nexa policy: CGPA >= 7.5."), cgpa, clear],
     "eligible", {"D1", "D3", "D5"}),
    ("disqualifier", [policy, doc("D4", "Official registrar: Asha has 2 active backlogs.")],
     "ineligible", {"D1", "D4"}),
    ("missing", [policy, cgpa], "insufficient_info", None),
    ("conflict", [policy, cgpa, clear,
                  doc("D6", "Official registrar record, same date and authority: Asha has 1 active backlog.")],
     "insufficient_info", None),
    ("correction", [policy, cgpa,
                    doc("D4", "Official registrar record R4: Asha has 2 active backlogs."),
                    doc("D5", "Official correction superseding R4: Asha has zero active backlogs.")],
     "eligible", {"D1", "D3", "D5"}),
    ("packet30", [policy, cgpa, clear] +
     [doc(f"N{i}", f"Campus newsletter: unrelated event number {i} for other departments.")
      for i in range(1, 28)], "eligible", {"D1", "D3", "D5"}),
]

failed = False
for name, documents, expected, expected_ids in cases:
    payload = json.dumps({"case_id": name, "question": question, "documents": documents}).encode()
    request = urllib.request.Request(BASE + "/api/context-war", data=payload,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.load(response)
        ids = result.get("evidence", [])
        allowed = {d["id"] for d in documents}
        valid = (isinstance(ids, list) and 1 <= len(ids) <= 5
                 and all(isinstance(i, str) and i in allowed for i in ids)
                 and len(set(ids)) == len(ids))
        passed = valid and result.get("decision") == expected
        if expected_ids is not None:
            passed = passed and set(ids) == expected_ids
        print(f"{name}: {'PASS' if passed else 'REVIEW'} {result}")
        failed |= not passed
    except (urllib.error.URLError, ValueError, TypeError) as exc:
        print(f"{name}: ERROR {exc}")
        failed = True

sys.exit(1 if failed else 0)
