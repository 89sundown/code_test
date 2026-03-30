import json
import os
import io
import pytest
import RDAP_parse 
from RDAP_parse import RDAPEnvelope, DomainParser, NameserverParser, EntityParser


def test_nameserver_parser_from_file():
    file_path = os.path.expanduser("~/dev/answers.20260324T184522Z.1774377922.730748177.c1c447f0-a02a-4209-8227-8f61afc60a14.jsonl")

    assert os.path.exists(file_path), f"Test file {file_path} not found."

    with open(file_path, "r") as f:
        first_line = f.readline()

    json_as_object = json.loads(first_line)
    envelope = RDAPEnvelope(json_as_object)
    parser = NameserverParser(envelope.rdap_payload)
    result = parser.nameservers

    assert len(result) == 4
    assert result[0] == "ns-cloud-a1.googledomains.com"
    assert result[1] == "ns-cloud-a2.googledomains.com"
    assert result[2] == "ns-cloud-a3.googledomains.com"
    assert result[3] == "ns-cloud-a4.googledomains.com"


def test_rdap_envelope_valid_payload():
    raw_payload = {
        "key": "liottaconsulting.com",
        "link": "https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM",
        "status": 200,
        "date": "2026-03-24T17:50:46Z",
        "rdap": {"objectClassName": "domain"},
    }

    envelope = RDAPEnvelope(raw_payload)

    assert envelope.dom == "liottaconsulting.com"
    assert envelope.date == "2026-03-24"
    assert envelope.http_status == 200
    assert envelope.rdap_payload == {"objectClassName": "domain"}
    assert envelope.has_rdap is True
    assert envelope.is_success is True


def test_domain_parser_src_extraction():
    rdap_payload = {
        "objectClassName": "domain",
        "links": [
            {
                "rel": "self",
                "href": "https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM",
            }
        ],
    }

    parser = DomainParser(rdap_payload)

    assert parser.src == "https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM"


def test_rdap_envelope_missing_rdap():
    raw_payload = {
        "key": "liottaconsulting.com",
        "status": 200,
    }

    envelope = RDAPEnvelope(raw_payload)

    assert envelope.has_rdap is False
    assert envelope.rdap_payload == {}
    assert envelope.is_success is True


def test_rdap_envelope_failed_status():
    raw_payload = {
        "key": "liottaconsulting.com",
        "status": 404,
        "rdap": {"error": "not found"},
    }

    envelope = RDAPEnvelope(raw_payload)

    assert envelope.is_success is False
    assert envelope.has_rdap is True


def test_rdap_envelope_empty_date():
    raw_payload = {"key": "liottaconsulting.com", "date": ""}

    envelope = RDAPEnvelope(raw_payload)

    assert envelope.date == ""


def test_entity_parser_interactive_debug():
    file_path = os.path.expanduser("~/dev/answers.20260324T184522Z.1774377922.730748177.c1c447f0-a02a-4209-8227-8f61afc60a14.jsonl")

    assert os.path.exists(file_path), f"Test file {file_path} not found."

    with open(file_path, "r") as f:
        for line in f:
            if not line.strip():
                continue

            json_as_object = json.loads(line)
            envelope = RDAPEnvelope(json_as_object)

            if not envelope.is_success or not envelope.has_rdap:
                continue

            parser = EntityParser(envelope.rdap_payload)

            assert parser is not None