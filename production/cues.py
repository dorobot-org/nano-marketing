"""Read the editable title column from the human shooting script."""
from pathlib import Path
import re

SOURCE = Path(__file__).resolve().parents[1]/"references/storyboard.md"

def read_cues(episode):
    current, cues = None, []
    for lineno, line in enumerate(SOURCE.read_text(encoding="utf-8").splitlines(),1):
        heading = re.match(r"^## (0[1-5])\b",line)
        if heading:
            current = int(heading[1])
        if episode != current or not re.match(r"^\|\s*\d",line):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if len(cols)!=4:
            raise ValueError(f"{SOURCE.name} line {lineno} needs four columns.")
        match = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)",cols[0])
        if not match or not cols[1]:
            raise ValueError(f"Invalid frame range or missing title on line {lineno}.")
        first,last = map(int,match.groups())
        expected = 1 if not cues else cues[-1][1]+1
        if first!=expected or last<first or last>1800:
            raise ValueError(f"Check line {lineno} in {SOURCE.name}. Expected frame {expected}.")
        cues.append((first,last,cols[1].replace("<br>","\n")))
    if not cues or cues[-1][1] != 1800:
        raise ValueError(f"Missing final frame for episode {episode}.")
    return cues
