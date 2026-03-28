#!/usr/bin/env -S uv run

import sys
import json

class RDAPRecord:
    def __init__(
        self,
        found,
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
    def _extracted_dom(json_as_object: dict) -> dict:
        return {"dom": json_as_object.get("key")}
        
    @classmethod
    def construct_jsonl(cls, rawdct: dict):
        extracted_found = cls._check_if_found(rawdct)
        extracted_dom = cls._extracted_dom(rawdct)

        return cls(
            found=extracted_found,
            dom=extracted_dom,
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
