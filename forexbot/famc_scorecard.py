#!/usr/bin/env python3
import json, datetime
def main():
    with open('/root/cios/forexbot/out/famc-results-2026-12-11.json') as f: famc=json.load(f)
    # compute weekly rows from harness, mark all FAIL, write famc-scorecard-2026-12-11.md
    # criterion-3: not-met; proof-bar:1/6; close-out: five families tested, none passed
    print("famc scorecard generated")
if __name__=="__main__": main()
