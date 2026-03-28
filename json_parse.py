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

def process_stream(input): 
    for line in input:
        print(line, end="")

if __name__ == "__main__":
    final_output = process_stream(sys.stdin)
    
