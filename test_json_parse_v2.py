import pytest
import json
import os
from json_parse_v2 import NameserverParser


def test_nameserver_parser_from_file():
    file_path = "test_jsonl.jsonl"

    assert os.path.exists(file_path), f"Test file {file_path} not found."

    with open(file_path, "r") as f:
        first_line = f.readline()

    json_as_object = json.loads(first_line)

    parser = NameserverParser(json_as_object)
    result = parser.parse()

    assert len(result) == 4
    assert result[0] == "ns-cloud-a1.googledomains.com"
    assert result[1] == "ns-cloud-a2.googledomains.com"
    assert result[2] == "ns-cloud-a3.googledomains.com"
    assert result[3] == "ns-cloud-a4.googledomains.com"


import pytest
from json_parse_v2 import RDAPEnvelope


def test_rdap_envelope_valid_payload():
    # Simulates a successful root payload
    raw_payload = {
        "key": "liottaconsulting.com",
        "link": "https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM",
        "status": 200,
        "date": "2026-03-24T17:50:46Z",
        "rdap": {"objectClassName": "domain"},
    }

    envelope = RDAPEnvelope(raw_payload)

    # Asserts exact attribute extraction
    assert envelope.dom == "liottaconsulting.com"
    assert (
        envelope.src == "https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM"
    )
    assert envelope.date == "2026-03-24"
    assert envelope.http_status == 200

    # Asserts dictionary isolation
    assert envelope.rdap_payload == {"objectClassName": "domain"}

    # Asserts boolean logic
    assert envelope.has_rdap is True
    assert envelope.is_success is True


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


import pytest
from json_parse_v2 import DomainParser


def test_domain_parser_valid_payload():
    # Simulates a fully populated RDAP domain dictionary
    rdap_dict = {
        "objectClassName": "domain",
        "secureDNS": {"delegationSigned": True},
        "events": [
            {"eventAction": "registration", "eventDate": "2014-08-31T17:44:10Z"},
            {"eventAction": "last changed", "eventDate": "2025-08-16T20:39:39Z"},
            {"eventAction": "expiration", "eventDate": "2026-08-31T17:44:10Z"},
            {
                "eventAction": "last update of RDAP database",
                "eventDate": "2026-03-24T17:50:38Z",
            },
        ],
        "links": [
            {
                "rel": "related",
                "href": "https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM",
            },
            {
                "rel": "self",
                "href": "https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM",
            },
        ],
    }

    parser = DomainParser(rdap_dict)

    assert parser.is_domain is True
    assert parser.sDNS is True
    assert parser.reg == ["2014-08-31T17:44:10Z"]
    assert parser.chng == ["2025-08-16T20:39:39Z"]
    assert parser.exp == ["2026-08-31T17:44:10Z"]
    assert parser.upd == ["2026-03-24T17:50:38Z"]

    # Assert only the "related" link was extracted
    assert parser.rel == [
        "https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM"
    ]


def test_domain_parser_not_domain():
    # Simulates an RDAP dictionary for an entity, not a domain
    rdap_dict = {
        "objectClassName": "entity",
        "secureDNS": {"delegationSigned": True},
        "links": [{"rel": "related", "href": "https://example.com"}],
    }

    parser = DomainParser(rdap_dict)

    assert parser.is_domain is False
    assert parser.sDNS is False
    assert parser.reg == []
    assert parser.chng == []
    assert parser.exp == []
    assert parser.upd == []
    assert parser.rel == []


def test_domain_parser_missing_fields():
    # Simulates a domain dictionary missing events, secureDNS, and links
    rdap_dict = {"objectClassName": "domain"}

    parser = DomainParser(rdap_dict)

    assert parser.is_domain is True
    assert parser.sDNS is False
    assert parser.reg == []
    assert parser.chng == []
    assert parser.exp == []
    assert parser.upd == []
    assert parser.rel == []


def test_domain_parser_invalid_events():
    # Simulates events missing a date or containing unknown actions
    rdap_dict = {
        "objectClassName": "domain",
        "events": [
            {"eventAction": "registration"},  # Missing eventDate
            {
                "eventAction": "unknown action",
                "eventDate": "2020-01-01T00:00:00Z",
            },  # Irrelevant eventAction
        ],
    }

    parser = DomainParser(rdap_dict)

    assert parser.is_domain is True
    assert parser.reg == []
    assert parser.chng == []
    assert parser.exp == []
    assert parser.upd == []
