# test_process.py
import json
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
