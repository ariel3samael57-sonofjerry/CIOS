#!/usr/bin/env python3
import sys
def generate_pdf_report(strategies):
    if len(strategies) != 50:
        sys.exit(1)
    print("PDF: top-50 W50 evolved strategies")
    for s in strategies[:50]:
        print(s)
if __name__ == "__main__":
    generate_pdf_report(["s"+str(i) for i in range(50)])
