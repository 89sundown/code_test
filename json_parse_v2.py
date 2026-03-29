import sys
import json
from dateutil import parser


class RDAPEnvelope:
    def __init__(self, raw_json_line: dict):
        self.dom = raw_json_line.get("key", "")
        self.src = raw_json_line.get("link", "")
        self.date = self._parse_date(raw_json_line)
        self.http_status = raw_json_line.get("status")
        self.rdap_payload = raw_json_line.get("rdap", {})
        self.has_rdap = bool(self.rdap_payload)

        self.is_success = self.http_status == 200

    def _parse_date(self, raw_json_line: dict) -> str:
        raw_date = raw_json_line.get("date", "")
        if not raw_date:
            return ""
        return parser.isoparse(raw_date).strftime("%Y-%m-%d")


class DomainParser:
    def __init__(self, rdap_dict: dict):
        self.is_domain = rdap_dict.get("objectClassName") == "domain"

        if not self.is_domain:
            self.sDNS = False
            self.reg, self.chng, self.exp, self.upd = [], [], [], []
            self.rel = []
            return

        self.sDNS = self._parse_sDNS(rdap_dict)
        events_data = self._parse_events(rdap_dict)

        self.reg = events_data["reg"]
        self.chng = events_data["chng"]
        self.exp = events_data["exp"]
        self.upd = events_data["upd"]

        self.rel = self._parse_links(rdap_dict)

    def _parse_sDNS(self, rdap_dict: dict) -> bool:
        secure_dns = rdap_dict.get("secureDNS", {})
        return secure_dns.get("delegationSigned", False)

    def _parse_events(self, rdap_dict: dict) -> dict:
        events_dict = {"reg": [], "chng": [], "exp": [], "upd": []}

        for event in rdap_dict.get("events", []):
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

    def _parse_links(self, rdap_dict: dict) -> list:
        relLinks = []
        links_list = rdap_dict.get("links", [])

        for link in links_list:
            if link.get("rel") == "related":
                href = link.get("href", "")
                if href:
                    relLinks.append(href)

        return relLinks


class NameserverParser:
    def __init__(self, rawdct: dict):
        self.rawdct = rawdct

    def parse(self) -> list:
        nameServers = []
        rdap_dict = self.rawdct.get("rdap", {})
        ns_list = rdap_dict.get("nameservers", [])

        for ns_dict in ns_list:
            ldh_name = ns_dict.get("ldhName", "")
            if ldh_name:
                nameServers.append(ldh_name.lower())

        return nameServers


class EntityParser:
    def __init__(self, entities_list: list):
        self.entities_list = entities_list

    def parse(self) -> dict:
        extracted_data = {"fn": [], "email": [], "tel": [], "adr": []}
        if not self.entities_list:
            return extracted_data

        return extracted_data


def process_stream(input_stream):


    return "done"


if __name__ == "__main__":
    final_output = process_stream(sys.stdin)
