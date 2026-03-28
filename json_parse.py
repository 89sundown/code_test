#!/usr/bin/env -S uv run

import sys
import json

class RDAPRecord:
    def __init__(self, found, dom, date, src, reg, chng, exp, upd, ns, rel, status, sDNS, roles):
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

def process_stream(input_stream): 
    for line in input_stream:

        if not line.strip():
            continue

        record_dict = json.loads(line)
        
        print("Data Type:", type(record_dict))     


if __name__ == "__main__":
    final_output = process_stream(sys.stdin)
    
