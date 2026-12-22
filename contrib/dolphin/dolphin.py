# dolphin.py stub (new file)
# full impl requires spec; tests will fail until expanded
def lex(src):
    toks = []
    for c in src:
        toks.append((c, ord(c)))
    return toks
def parse(toks): return toks
