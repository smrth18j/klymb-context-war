import json
import sys
import urllib.error
import urllib.request

BASE = (
    sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
).rstrip("/")


def doc(id, text):
    return {"id": id, "text": text}


policy = doc(
    "D1",
    "FINAL Nexa policy: CGPA >= 7.0 and zero active backlogs required."
)

cgpa = doc("D3", "Official transcript: Asha has CGPA 7.2.")

clear = doc(
    "D5",
    "Official registrar record: Asha has zero active backlogs."
)

question = "Does Asha qualify for Nexa?"


# --------------------------------------------------
# Original 6 tests
# --------------------------------------------------

cases = [
    (
        "eligible",
        [
            policy,
            doc("D2", "DRAFT Nexa policy: CGPA >= 7.5."),
            cgpa,
            clear,
        ],
        "eligible",
        {"D1", "D3", "D5"},
    ),

    (
        "disqualifier",
        [
            policy,
            doc("D4", "Official registrar: Asha has 2 active backlogs."),
        ],
        "ineligible",
        {"D1", "D4"},
    ),

    (
        "missing",
        [
            policy,
            cgpa,
        ],
        "insufficient_info",
        None,
    ),

    (
        "conflict",
        [
            policy,
            cgpa,
            clear,
            doc(
                "D6",
                "Official registrar record, same date and authority: "
                "Asha has 1 active backlog."
            ),
        ],
        "insufficient_info",
        None,
    ),

    (
        "correction",
        [
            policy,
            cgpa,
            doc(
                "D4",
                "Official registrar record R4: Asha has 2 active backlogs."
            ),
            doc(
                "D5",
                "Official correction superseding R4: "
                "Asha has zero active backlogs."
            ),
        ],
        "eligible",
        {"D1", "D3", "D5"},
    ),

    (
        "packet30",
        [
            policy,
            cgpa,
            clear,
        ] + [
            doc(
                f"N{i}",
                f"Campus newsletter: unrelated event {i} "
                "for other departments."
            )
            for i in range(1, 28)
        ],
        "eligible",
        {"D1", "D3", "D5"},
    ),
]


# --------------------------------------------------
# Additional 10 tests
# --------------------------------------------------

cases.extend([

    (
        "correction_chain",
        [
            policy,
            doc("D2", "Official initial transcript: Asha has CGPA 6.8."),
            doc(
                "D3",
                "Official correction: Asha has CGPA 6.9, superseding D2."
            ),
            doc(
                "D4",
                "Official correction: Asha has CGPA 7.3, superseding D3."
            ),
            clear,
        ],
        "eligible",
        {"D1", "D4", "D5"},
    ),

    (
        "conflicting_official",
        [
            policy,
            cgpa,
            clear,
            doc(
                "D6",
                "Official exam controller record, same date and authority "
                "as D5: Asha has 1 active backlog."
            ),
        ],
        "insufficient_info",
        {"D1", "D5", "D6"},
    ),

    (
        "unrelated_students",
        [
            policy,
            cgpa,
            doc(
                "D2",
                "Official transcript: Ashwin has CGPA 6.2 "
                "and 2 active backlogs."
            ),
            doc(
                "D4",
                "Official registrar record: Ananya has zero active backlogs."
            ),
            clear,
        ],
        "eligible",
        {"D1", "D3", "D5"},
    ),

    (
        "superseded_disqualifier",
        [
            policy,
            cgpa,
            doc(
                "D2",
                "Official registrar: Asha has 2 active backlogs."
            ),
            doc(
                "D4",
                "Official registrar correction: Asha has zero active "
                "backlogs, superseding D2."
            ),
        ],
        "eligible",
        {"D1", "D3", "D4"},
    ),

    (
        "conflicting_corrections",
        [
            policy,
            cgpa,
            doc(
                "D2",
                "Official registrar: Asha has 2 active backlogs."
            ),
            doc(
                "D4",
                "Official correction: Asha has zero active backlogs, "
                "superseding D2."
            ),
            doc(
                "D6",
                "Official correction, same date and authority as D4: "
                "Asha has 1 active backlog, superseding D2."
            ),
        ],
        "insufficient_info",
        {"D1", "D4", "D6"},
    ),

    (
        "disqualifier_over_missing_info",
        [
            policy,
            doc(
                "D3",
                "Official transcript: Asha has CGPA 6.5."
            ),
        ],
        "ineligible",
        {"D1", "D3"},
    ),

    (
        "disqualifier_over_conflict",
        [
            policy,
            doc(
                "D3",
                "Official transcript: Asha has CGPA 6.5."
            ),
            clear,
            doc(
                "D6",
                "Official registrar record, same date and authority "
                "as D5: Asha has 1 active backlog."
            ),
        ],
        "ineligible",
        {"D1", "D3"},
    ),

    (
        "draft_cannot_override_final",
        [
            policy,
            doc(
                "D2",
                "DRAFT Nexa policy: CGPA >= 8.0 and zero active backlogs."
            ),
            cgpa,
            clear,
        ],
        "eligible",
        {"D1", "D3", "D5"},
    ),

    (
        "missing_student_record",
        [
            policy,
            doc(
                "D2",
                "Official transcript: Ashwin has CGPA 8.1."
            ),
            doc(
                "D4",
                "Official registrar: Ananya has zero active backlogs."
            ),
        ],
        "insufficient_info",
        None,
    ),

    (
        "cgpa_boundary",
        [
            policy,
            doc(
                "D3",
                "Official transcript: Asha has CGPA 7.0."
            ),
            clear,
        ],
        "eligible",
        {"D1", "D3", "D5"},
    ),

])


# --------------------------------------------------
# Test runner
# --------------------------------------------------

def run_tests():
    passed = 0
    review = 0
    errors = 0

    print(f"\nTesting: {BASE}")
    print(f"Total cases: {len(cases)}")
    print("-" * 60)

    for name, documents, expected_decision, expected_ids in cases:

        payload = {
            "case_id": name,
            "question": question,
            "documents": documents,
        }

        request = urllib.request.Request(
            f"{BASE}/api/context-war",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                result = json.load(response)

            decision = result.get("decision")
            evidence = result.get("evidence")
            valid_ids = {d["id"] for d in documents}

            # Check evidence format and validity
            evidence_valid = (
                isinstance(evidence, list)
                and 1 <= len(evidence) <= 5
                and all(
                    isinstance(eid, str) and eid in valid_ids
                    for eid in evidence
                )
                and len(set(evidence)) == len(evidence)
            )

            # Check decision
            decision_correct = decision == expected_decision

            # Compare exact citations when expected IDs are specified
            if expected_ids is None:
                citations_correct = evidence_valid
            else:
                citations_correct = (
                    evidence_valid and set(evidence) == expected_ids
                )

            if decision_correct and citations_correct:
                print(f"{name}: PASS {result}")
                passed += 1
            else:
                print(f"{name}: REVIEW {result}")
                print(f"  Expected decision: {expected_decision}")

                if expected_ids is not None:
                    print(f"  Expected evidence: {sorted(expected_ids)}")

                print(f"  Evidence valid: {evidence_valid}")
                review += 1

        except urllib.error.HTTPError as exc:
            print(f"{name}: ERROR HTTP {exc.code}")
            errors += 1

        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            print(f"{name}: ERROR {exc}")
            errors += 1

    print("-" * 60)
    print(f"PASS:   {passed}/{len(cases)}")
    print(f"REVIEW: {review}")
    print(f"ERROR:  {errors}")
    print(f"Total:  {len(cases)}")

    if passed == len(cases):
        print("\nALL TESTS PASSED")
    else:
        print("\nSome tests need review.")

    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(run_tests())