import ast, os, json, sys
def check(job, diff, tree):
    reasons = []
    if any(x in diff for x in ['pass', 'TODO', 'NotImplemented', 'MockTangle']):
        reasons.append('stub_or_mock')
    if 'def ' in diff and diff.count('(') > diff.count(')')-1 and tree.count(diff.split('def ')[-1].split('(')[0]) < 2:
        reasons.append('unwired')
    for imp in [l for l in diff.splitlines() if l.startswith('import ')]:
        mod = imp.split()[-1]
        if not any(mod in f for f in os.listdir(tree)):
            reasons.append('bad_import')
    verdict = len(reasons) == 0
    with open('/root/cios/out/cios-queue/diff-gate-metrics.jsonl','a') as f:
        f.write(json.dumps({'job':job,'verdict':verdict,'reasons':reasons})+'\n')
    return verdict, reasons
if __name__ == '__main__':
    print(check(sys.argv[1], open(sys.argv[2]).read(), sys.argv[3]))
