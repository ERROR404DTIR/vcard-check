#!/usr/bin/env python3
"""Validate vCard 3.0/4.0 files without external dependencies."""
import argparse, re, sys
from pathlib import Path

def validate(text):
    errors=[]; warnings=[]; cards=[]; current=None
    for no, raw in enumerate(text.splitlines(), 1):
        line=raw.strip()
        if line.upper()=="BEGIN:VCARD":
            if current is not None: errors.append(f"{no}: nested BEGIN:VCARD")
            current={"line":no,"props":[]}; cards.append(current)
        elif line.upper()=="END:VCARD":
            if current is None: errors.append(f"{no}: END:VCARD without BEGIN")
            else:
                names=[p.split(":",1)[0].split(";",1)[0].upper() for p in current["props"] if ":" in p]
                if "VERSION" not in names: warnings.append(f"{current['line']}: missing VERSION")
                if not any(n in names for n in ("FN","N")): warnings.append(f"{current['line']}: missing FN/N")
                current=None
        elif current is not None and line and not line.startswith((" ","\t")):
            if ":" not in line: errors.append(f"{no}: property has no colon")
            else: current["props"].append(line)
        elif current is None and line: errors.append(f"{no}: content outside a card")
    if current is not None: errors.append(f"{current['line']}: unclosed VCARD")
    if not cards: errors.append("No VCARD records found")
    for card in cards:
        keys=[p.split(":",1)[0].split(";",1)[0].upper() for p in card["props"] if ":" in p]
        for key in set(keys):
            if keys.count(key)>1 and key in ("FN","N","VERSION"): warnings.append(f"{card['line']}: repeated {key}")
    return errors,warnings,len(cards)

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("file",type=Path); args=ap.parse_args()
    try: data=args.file.read_text(encoding="utf-8-sig")
    except OSError as e: print(f"error: {e}",file=sys.stderr); return 2
    errors,warnings,count=validate(data)
    for x in errors: print("ERROR",x)
    for x in warnings: print("WARN ",x)
    print(f"{count} card(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0
if __name__=="__main__": raise SystemExit(main())
