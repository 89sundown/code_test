# test_process.py
import json
from json_parse import RDAPRecord
from json_parse import process_stream
import subprocess


def test_stdin():
    """
    This is a sanity check. with open() replicates cat and subprocess replicates cat | <my program>
    """
    test_file = "challenge/answers.20260324T175046Z.1774374646.515197515.f9fdcde0-675a-4081-b955-c1d02c218331.jsonl"

    with open(test_file, "r", encoding="utf-8") as json_file:
        original_text = json_file.read()

    process = subprocess.run(
        ["uv", "run", "json_parse.py"],
        input=original_text,
        capture_output=True,
        text=True,
    )

    assert process.stdout == original_text


def test_view_output_c1d02c218331():
    test_file = "challenge/answers.20260324T175046Z.1774374646.515197515.f9fdcde0-675a-4081-b955-c1d02c218331.jsonl"

    with open(test_file, "r", encoding="utf-8") as f:
        file_content = f.read()

    process = subprocess.run(
        ["uv", "run", "json_parse.py"],
        input=file_content,
        capture_output=True,
        text=True,
    )

    print("\n--- TERMINAL OUTPUT ---")
    print(process.stdout)
    print("-----------------------")

    assert process.returncode == 0


def test_view_output_8f61afc60a14():
    test_file = "challenge/answers.20260324T184522Z.1774377922.730748177.c1c447f0-a02a-4209-8227-8f61afc60a14.jsonl"

    with open(test_file, "r", encoding="utf-8") as f:
        file_content = f.read()

    process = subprocess.run(
        ["uv", "run", "json_parse.py"],
        input=file_content,
        capture_output=True,
        text=True,
    )

    print("\n--- TERMINAL OUTPUT ---")
    print(process.stdout)
    print("-----------------------")

    assert process.returncode == 0


def test_expected_output_c1d02c218331():
    input_file_path = "challenge/answers.20260324T175046Z.1774374646.515197515.f9fdcde0-675a-4081-b955-c1d02c218331.jsonl"
    expected_file_path = "challenge/answers.20260324T175046Z.1774374646.515197515.f9fdcde0-675a-4081-b955-c1d02c218331.expected.jsonl"

    with open(input_file_path, "r", encoding="utf-8") as input_file:
        actual_results = process_stream(input_file)

    expected_results = []
    with open(expected_file_path, "r", encoding="utf-8") as expected_file:
        for line in expected_file:
            if line.strip():
                expected_results.append(json.loads(line))

    assert actual_results == expected_results


def test_expected_output_8f61afc60a14():
    input_file_path = "challenge/answers.20260324T184522Z.1774377922.730748177.c1c447f0-a02a-4209-8227-8f61afc60a14.jsonl"
    expected_file_path = "challenge/answers.20260324T184522Z.1774377922.730748177.c1c447f0-a02a-4209-8227-8f61afc60a14.expected.jsonl"

    with open(input_file_path, "r", encoding="utf-8") as input_file:
        actual_results = process_stream(input_file)

    expected_results = []
    with open(expected_file_path, "r", encoding="utf-8") as expected_file:
        for line in expected_file:
            if line.strip():
                expected_results.append(json.loads(line))

    assert actual_results == expected_results


def test_extract_events_exact_match():
    # 1. The exact mock payload
    test_payload = {
        "events": [
            {"eventAction": "registration", "eventDate": "2014-08-31T17:44:10Z"},
            {"eventAction": "expiration", "eventDate": "2026-08-31T17:44:10Z"},
            {"eventAction": "last changed", "eventDate": "2025-08-16T20:39:39Z"},
            {
                "eventAction": "last update of RDAP database",
                "eventDate": "2026-03-24T17:50:38Z",
            },
        ]
    }

    # 2. Execute the single-pass extraction method
    actual_events = RDAPRecord._extract_all_events(test_payload)

    # 3. Assert the output dictionary keys match the expected arrays
    assert actual_events["reg"] == ["2014-08-31T17:44:10Z"]
    assert actual_events["exp"] == ["2026-08-31T17:44:10Z"]
    assert actual_events["chng"] == ["2025-08-16T20:39:39Z"]
    assert actual_events["upd"] == ["2026-03-24T17:50:38Z"]


def test_extract_events_ns():
    test_payload = {
        "nameservers": [
            {
                "objectClassName": "nameserver",
                "ldhName": "NS-CLOUD-A1.GOOGLEDOMAINS.COM",
            },
            {
                "objectClassName": "nameserver",
                "ldhName": "NS-CLOUD-A2.GOOGLEDOMAINS.COM",
            },
            {
                "objectClassName": "nameserver",
                "ldhName": "NS-CLOUD-A3.GOOGLEDOMAINS.COM",
            },
            {
                "objectClassName": "nameserver",
                "ldhName": "NS-CLOUD-A4.GOOGLEDOMAINS.COM",
            },
        ]
    }

    actual_ns = RDAPRecord._extracted_events_ns(test_payload)

    expected_ns = [
        "ns-cloud-a1.googledomains.com",
        "ns-cloud-a2.googledomains.com",
        "ns-cloud-a3.googledomains.com",
        "ns-cloud-a4.googledomains.com",
    ]

    assert actual_ns == expected_ns


def test_extracted_rel():
    test_payload = {
        "rdap": {
            "links": [
                {
                    "value": "https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM",
                    "rel": "self",
                    "href": "https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM",
                    "type": "application/rdap+json",
                },
                {
                    "value": "https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM",
                    "rel": "related",
                    "href": "https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM",
                    "type": "application/rdap+json",
                },
            ],
            "status": ["client delete prohibited", "client transfer prohibited"],
        }
    }

    actual_rel = RDAPRecord._extracted_rel(test_payload)

    expected_rel = ["https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM"]

    assert actual_rel == expected_rel


def test_extracted_status():
    test_payload = {
        "rdap": {"status": ["client delete prohibited", "client transfer prohibited"]}
    }

    actual_status = RDAPRecord._extracted_status(test_payload)

    expected_status = ["client delete prohibited", "client transfer prohibited"]

    assert actual_status == expected_status
