import sys
import json
from dateutil import parser


class RDAPEnvelope:
    def __init__(self, raw_json_line: dict)-> None:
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
        try:
            return parser.isoparse(raw_date).strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            return raw_date


class DomainParser:
    def __init__(self, rdap_dict: dict) -> None:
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

    def _parse_events(self, rdap_dict: dict)-> dict[str, list[str]]:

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

    def _parse_links(self, rdap_dict: dict) -> list[str]:
        relLinks = []
        links_list = rdap_dict.get("links", [])

        for link in links_list:
            if link.get("rel") == "related":
                href = link.get("href", "")
                if href:
                    relLinks.append(href)

        return relLinks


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
        roles_dict = {"roles": {}}
        stack = rdap_dict.get("entities", []).copy()

        while stack:
            entity = stack.pop()
            roles_list = entity.get("roles", [""])
            role_string = roles_list[0] if roles_list else None
            vcardArray = entity.get("vcardArray", [])
            
            if vcardArray and len(vcardArray) > 1:
                if len(vcardArray[1]) > 2:
                    if role_string not in roles_dict["roles"]:
                        roles_dict["roles"][role_string] = {}
                    
                    for prop in vcardArray[1][2:]:
                        
                        if len(prop) >= 4:
                            prop_name = prop[0]   
                            prop_value = prop[3]  
                        
                            if prop_name not in roles_dict["roles"][role_string]:
                                roles_dict["roles"][role_string][prop_name] = []
                            roles_dict["roles"][role_string][prop_name].append(prop_value)



            nested_ent = entity.get("entities", [])
            stack.extend(nested_ent)
        return roles_dict


            

  



 
        
        



