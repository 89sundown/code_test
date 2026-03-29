# test_process.py
import json
from json_parse import RDAPRecord
from json_parse import process_stream
import subprocess


def test_stdin():
    """
    This is a sanity check with open() replicates cat and subprocess replicates cat | <my program>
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

    actual_events = RDAPRecord._extract_all_events(test_payload)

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



def test_extract_roles_broad_structure():
    raw_json_line = """{"key":"liottaconsulting.com","type":"domain","link":"https://rdap.verisign.com/com/v1/domain/liottaconsulting.com","response":"HTTP/1.1 200 OK","status":200,"date":"20260324T175046Z","rdap":{"objectClassName":"domain","handle":"1873555856_DOMAIN_COM-VRSN","ldhName":"LIOTTACONSULTING.COM","links":[{"value":"https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM","rel":"self","href":"https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM","type":"application/rdap+json"},{"value":"https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM","rel":"related","href":"https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM","type":"application/rdap+json"}],"status":["client delete prohibited","client transfer prohibited"],"entities":[{"objectClassName":"entity","handle":"895","roles":["registrar"],"links":[{"href":"http://domains2.squarespace.com","type":"text/html","value":"https://rdap.squarespace.domains/","rel":"about"}],"publicIds":[{"type":"IANA Registrar ID","identifier":"895"}],"vcardArray":["vcard",[["version",{},"text","4.0"],["fn",{},"text","Squarespace Domains II LLC"]]],"entities":[{"objectClassName":"entity","roles":["abuse"],"vcardArray":["vcard",[["version",{},"text","4.0"],["fn",{},"text",""],["tel",{"type":"voice"},"uri","tel:+1.6466935324"],["email",{},"text","abuse-complaints@squarespace.com"]]]}]}],"events":[{"eventAction":"registration","eventDate":"2014-08-31T17:44:10Z"},{"eventAction":"expiration","eventDate":"2026-08-31T17:44:10Z"},{"eventAction":"last changed","eventDate":"2025-08-16T20:39:39Z"},{"eventAction":"last update of RDAP database","eventDate":"2026-03-24T17:50:38Z"}],"secureDNS":{"delegationSigned":true,"dsData":[{"keyTag":26006,"algorithm":8,"digestType":2,"digest":"8AAAD0E3FAAEFF38DCFE9C8ECB9194C9FFE9B421A767BB90093528B21B550154"}]},"nameservers":[{"objectClassName":"nameserver","ldhName":"NS-CLOUD-A1.GOOGLEDOMAINS.COM"},{"objectClassName":"nameserver","ldhName":"NS-CLOUD-A2.GOOGLEDOMAINS.COM"},{"objectClassName":"nameserver","ldhName":"NS-CLOUD-A3.GOOGLEDOMAINS.COM"},{"objectClassName":"nameserver","ldhName":"NS-CLOUD-A4.GOOGLEDOMAINS.COM"}],"rdapConformance":["rdap_level_0","icann_rdap_technical_implementation_guide_1","icann_rdap_response_profile_1"],"notices":[{"title":"Terms of Service","description":["Service subject to Terms of Use."],"links":[{"href":"https://www.verisign.com/domain-names/registration-data-access-protocol/terms-service/index.xhtml","type":"text/html","value":"https://rdap.verisign.com/com/v1/domain/liottaconsulting.com","rel":"terms-of-service"}]},{"title":"Status Codes","description":["For more information on domain status codes, please visit https://icann.org/epp"],"links":[{"href":"https://icann.org/epp","type":"text/html"}]},{"title":"RDDS Inaccuracy Complaint Form","description":["URL of the ICANN RDDS Inaccuracy Complaint Form: https://icann.org/wicf"],"links":[{"href":"https://icann.org/wicf","type":"text/html","value":"https://rdap.verisign.com/com/v1/domain/liottaconsulting.com","rel":"help"}]}]}}"""
    
    json_as_object = json.loads(raw_json_line)
    
    extracted_roles = RDAPRecord._extracted_roles(json_as_object)    
    
    print("\n--- ACTUAL OUTPUT DICTIONARY ---")
    print(json.dumps(extracted_roles, indent=2))
    
    # Structural Assertions
    assert "abuse" in extracted_roles, "The 'abuse' key is missing from the dictionary."
    
    abuse_data = extracted_roles["abuse"]
    
    assert "tel" in abuse_data, "The 'tel' key is missing from the abuse role."
    assert isinstance(abuse_data["tel"], list), "The 'tel' value must be an array (list)."
    assert len(abuse_data["tel"]) > 0, "The 'tel' array is empty."
    
    assert "email" in abuse_data, "The 'email' key is missing from the abuse role."
    assert isinstance(abuse_data["email"], list), "The 'email' value must be an array (list)."
    assert len(abuse_data["email"]) > 0, "The 'email' array is empty."