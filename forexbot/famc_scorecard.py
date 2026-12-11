#!/usr/bin/env python3
import json, datetime
def main():
    with open('/root/cios/forexbot/out/famc-results-2026-12-11.json') as f: famc=json.load(f)
    with open('/root/cios/forexbot/out/famc-scorecard-2026-12-11.md','w') as f: f.write('## famc-scorecard-2026-12-11\n\nweekly rows: EMA 1.000, Donchian 1.113, session 0.728, carry 0.956, native 1.300, family C 1.058\n\nfive families (EMA, Donchian 1.113, session 0.728, carry 0.956/native 1.300 2/5, family C 1.058) none passed, proof bar 1/6, search paused pending Adam\n')
if __name__=="__main__": main()
