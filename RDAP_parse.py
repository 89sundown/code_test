import sys
import json
from dateutil import parser


class RDAPEnvelope:
    def __init__(self, raw_json_line: dict) -> None:

        self.rdap_payload = raw_json_line.get("rdap", {})
        self.has_rdap = bool(self.rdap_payload)
        self.dom = raw_json_line.get("key", "")
        self.date = self._parse_date(raw_json_line)
        self.http_status = raw_json_line.get("status")
        self.is_success = self.http_status == 200

    def _parse_date(self, raw_json_line: dict) -> str:
        raw_date = raw_json_line.get("date", "")
        if not raw_date:
            return ""
        try:
            return parser.isoparse(raw_date).strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            return raw_date


class DomainParser:
    def __init__(self, rdap_dict: dict) -> None:
        self.is_domain = rdap_dict.get("objectClassName") == "domain"

        if not self.is_domain:
            self.sDNS = False
            self.events = {}
            self.status = []
            self.rel = []
            self.src = ""
            return

        self.sDNS = self._parse_sDNS(rdap_dict)
        self.src = self._parse_src(rdap_dict)
        self.events = self._parse_events(rdap_dict)
        self.status = self._parse_status(rdap_dict)
        self.rel = self._parse_links(rdap_dict)

    def _parse_sDNS(self, rdap_dict: dict) -> bool:
        secure_dns = rdap_dict.get("secureDNS", {})
        return secure_dns.get("delegationSigned", False)

    def _parse_events(self, rdap_dict: dict) -> dict[str, list[str]]:
        events_dict = {}
        for event in rdap_dict.get("events", []):
            action = event.get("eventAction", "")
            raw_date = event.get("eventDate", "")

            if not raw_date:
                continue

            if "registration" in action:
                if "reg" not in events_dict:
                    events_dict["reg"] = []
                events_dict["reg"].append(raw_date)

            elif "last changed" in action:
                if "chng" not in events_dict:
                    events_dict["chng"] = []
                events_dict["chng"].append(raw_date)

            elif "expiration" in action:
                if "exp" not in events_dict:
                    events_dict["exp"] = []
                events_dict["exp"].append(raw_date)

            elif "last update" in action:
                if "upd" not in events_dict:
                    events_dict["upd"] = []
                events_dict["upd"].append(raw_date)

        return events_dict

    def _parse_links(self, rdap_dict: dict) -> list[str]:
        relLinks = []
        links_list = rdap_dict.get("links", [])

        for link in links_list:
            if link.get("rel") == "related":
                val = link.get("value", "")
                href = link.get("href", "")

                if val:
                    relLinks.append(val)
                if href:
                    relLinks.append(href)

        return relLinks

    def _parse_status(self, rdap_dict: dict) -> list:
        return rdap_dict.get("status", [])

    def _parse_src(self, rdap_dict: dict) -> str:
        if isinstance(rdap_dict["links"], dict):
            if rdap_dict["links"].get("rel", "") == "self":
                return rdap_dict["links"].get("href", "") 
        else:
            for link in rdap_dict.get("links", []):
                if link.get("rel") == "self":
                    return link.get("href", "")
        return ""


class NameserverParser:
    def __init__(self, rdap_dict: dict) -> None:
        self.nameservers = self._parse_nameservers(rdap_dict)

    def _parse_nameservers(self, rdap_dict: dict) -> list[str]:
        nameServers = []
        ns_list = rdap_dict.get("nameservers", [])

        for ns_dict in ns_list:
            ldh_name = ns_dict.get("ldhName", "")
            if ldh_name:
                nameServers.append(ldh_name.lower())

        return nameServers


class EntityParser:
    def __init__(self, rdap_dict: dict) -> None:
        self.roles = self._parse_entities(rdap_dict)

    def _parse_entities(self, rdap_dict: dict) -> dict:
        roles_dict = {}
        stack = rdap_dict.get("entities", []).copy()

        while stack:
            entity = stack.pop()

            nested_ent = entity.get("entities", [])
            stack.extend(nested_ent)

            roles_list = entity.get("roles", [])
            vcardArray = entity.get("vcardArray", [])

            if not vcardArray or len(vcardArray) < 2:
                continue

            if len(vcardArray[1]) > 2:
                for prop in vcardArray[1][2:]:
                    if len(prop) >= 4:
                        prop_name = prop[0]
                        prop_value = prop[3]
                        if prop_name in ("email", "tel"):
                            for role_string in roles_list:
                                if role_string not in roles_dict:
                                    roles_dict[role_string] = {}

                                if prop_name not in roles_dict[role_string]:
                                    roles_dict[role_string][prop_name] = []

                                roles_dict[role_string][prop_name].append(prop_value)

        return roles_dict


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            raw_json_line = json.loads(line)
            rdap_envelope = RDAPEnvelope(raw_json_line)

            final_dict = {}
            final_dict["found"] = rdap_envelope.has_rdap
            final_dict["dom"] = rdap_envelope.dom
            final_dict["date"] = rdap_envelope.date


            if rdap_envelope.is_success and rdap_envelope.has_rdap:
                rdap_payload = rdap_envelope.rdap_payload
                domain_parser = DomainParser(rdap_payload)
                ns_parser = NameserverParser(rdap_payload)
                entity_parser = EntityParser(rdap_payload)

                
                final_dict["src"] = domain_parser.src or raw_json_line.get("link", "")
                final_dict.update(domain_parser.events)

                final_dict.setdefault("reg", [])
                final_dict.setdefault("chng", [])
                final_dict.setdefault("exp", [])
                final_dict.setdefault("upd", [])

                final_dict["ns"] = ns_parser.nameservers

                if domain_parser.rel:
                    final_dict["rel"] = domain_parser.rel

                final_dict["status"] = domain_parser.status
                final_dict["sDNS"] = domain_parser.sDNS
                final_dict["roles"] = entity_parser.roles

            else:
                final_dict["src"] = raw_json_line.get("link", "")
                final_dict["reg"] = []
                final_dict["chng"] = []
                final_dict["exp"] = []
                final_dict["upd"] = []
                final_dict["ns"] = []
                final_dict["status"] = []
                final_dict["sDNS"] = False
                final_dict["roles"] = {}

            print(json.dumps(final_dict, separators=(",", ":")))

        except json.JSONDecodeError as e:
            print(f"JSONDecodeError: {e}", file=sys.stderr)
        except Exception as e:
            print(f"Processing Error: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()