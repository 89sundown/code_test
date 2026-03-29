#!/usr/bin/env -S uv run

import sys
import json
from dateutil import parser


class RDAPRecord:
    def __init__(
        self,
        found=False,
        dom=None,
        date=None,
        src=None,
        reg=None,
        chng=None,
        exp=None,
        upd=None,
        ns=None,
        rel=None,
        status=None,
        sDNS=None,
        roles=None,
    ):
        self.found = found
        self.dom = dom
        self.date = date
        self.src = src
        self.reg = reg
        self.chng = chng
        self.exp = exp
        self.upd = upd
        self.ns = ns
        self.rel = rel
        self.status = status
        self.sDNS = sDNS
        self.roles = roles

    @staticmethod
    def _check_if_found(json_as_object: dict) -> bool:
        return "rdap" in json_as_object

    @staticmethod
    def _extracted_dom(json_as_object: dict) -> str:
        return json_as_object.get("key", "")

    @staticmethod
    def _extracted_date(json_as_object: dict) -> str:
        raw_date = json_as_object.get("date", "")
        if not raw_date:
            return raw_date
        else:
            try:
                parsed_date = parser.parse(raw_date)
                return parsed_date.strftime("%Y-%m-%d")
            except Exception:
                return raw_date

    @staticmethod
    def _extracted_src(json_as_object: dict) -> str:
        return json_as_object.get("link", "")

    @staticmethod
    def _extract_all_events(json_as_object: dict) -> dict:
        events_dict = {
            "reg": [],
            "chng": [],
            "exp": [],
            "upd": []
        }
        for event in json_as_object.get("events", []):
            action = event.get("eventAction", "")
            raw_date = event.get("eventDate", "")
            
            if not raw_date:
                continue
                
            if "registration" in action:
                events_dict["reg"].append(raw_date)
            elif "last changed" in action:
                events_dict["chng"].append(raw_date)
            elif "expiration" in action:
                events_dict["exp"].append(raw_date)
            elif "last update" in action:
                events_dict["upd"].append(raw_date)
                
        return events_dict
    
    @staticmethod
    def _extracted_events_ns(json_as_object: dict) -> list:
        nameServers = []
        for ns in json_as_object.get("nameservers", []):
            ldh_name = ns.get("ldhName", "").lower()
            if ldh_name: 
                nameServers.append(ldh_name)
        return nameServers

    @staticmethod
    def _extracted_rel(json_as_object: dict) -> list:
        relLinks = []
        rdap_dict = json_as_object.get("rdap", {})
        links_list = rdap_dict.get("links", [])
        for link in links_list:
            if link.get("rel") == "related":
                href = link.get("href", "")
                if href:
                    relLinks.append(href)
        return relLinks
    
    @staticmethod
    def _extracted_status(json_as_object: dict) -> list:
        rdap_dict = json_as_object.get("rdap", {})
        status = rdap_dict.get("status", [])
        return status
    
    @staticmethod
    def _extracted_sDNS(json_as_object: dict) -> list:
        rdap_dict = json_as_object.get("rdap", {})
        secure_dns = rdap_dict.get("secureDNS", {})
        return secure_dns.get("delegationSigned", False)
    
    @staticmethod
    def _extracted_roles(json_as_object: dict) -> dict:
        rdap_dict = json_as_object.get("rdap", {})
        if rdap_dict:
            return rdap_dict
        rdap_entities = rdap_dict.get("entities", [])
        entities = rdap_dict.get(rdap_entities[0]["entities"], [])
        return {}

    
    @classmethod
    def construct_jsonl(cls, rawdct: dict):
        extracted_found = cls._check_if_found(rawdct)
        extracted_dom = cls._extracted_dom(rawdct)
        extracted_date = cls._extracted_date(rawdct)
        extracted_src = cls._extracted_src(rawdct)
        all_events = cls._extract_all_events(rawdct)
        extracted_ns = cls._extracted_events_ns(rawdct)
        extracted_rel = cls._extracted_rel(rawdct)
        extracted_status = cls._extracted_status(rawdct)
        extracted_sdns = cls._extracted_sDNS(rawdct)

        return cls(
            found=extracted_found,
            dom=extracted_dom,
            date=extracted_date,
            src=extracted_src,
            reg=all_events["reg"],
            exp=all_events["exp"],
            chng=all_events["chng"],
            upd=all_events["upd"],
            ns=extracted_ns,
            rel=extracted_rel,
            status=extracted_status,
            sDNS=extracted_sdns
        )


def process_stream(input_stream):
    for line in input_stream:
        if not line.strip():
            continue

        try:
            json_as_object = json.loads(line)
            one_record = RDAPRecord.construct_jsonl(json_as_object)

            print("Data Type:", type(json_as_object))
            print("RDAP Key: ", json_as_object["rdap"])

        except json.JSONDecodeError:
            continue

    return "done"


if __name__ == "__main__":
    final_output = process_stream(sys.stdin)

