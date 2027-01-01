import json
import re
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent
source = json.loads((ROOT / "lyrics" / "unstuck-lines.json").read_text(encoding="utf-8"))
answer_data = json.loads((ROOT / "word-queue" / "answers.json").read_text(encoding="utf-8"))
answers = {a["word"]: a for a in answer_data.get("answers", [])}
token_re = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*")

# Contractions explicitly grouped by the user with their base spelling.
ALIASES = {"what's": "what", "What's": "what"}

def category(word):
    return ALIASES.get(word, word)

occurrences = []
for segment in source["segments"]:
    for token in token_re.findall(segment["text"]):
        key = category(token)
        occurrences.append({
            "position": len(occurrences) + 1,
            "line": segment["line"],
            "kind": segment.get("kind", "main"),
            "word": token,
            "category": key,
            "answer": answers.get(key) or answers.get(token),
            "excluded": len(token) <= 2
        })

counts = Counter(x["category"] for x in occurrences if not x["excluded"])
first_seen = list(dict.fromkeys(x["category"] for x in occurrences if not x["excluded"]))
answered = [w for w in first_seen if w in answers]
unanswered = [w for w in first_seen if w not in answers]

wb = Workbook()
ws = wb.active
ws.title = "Answer the rest"
ws.append(["UNSTUCK — finish the word questionnaire"])
ws.append(["Answer each remaining word once. Exact duplicates are grouped; 1- and 2-letter words are automatically excluded."])
ws.append(["For contractions grouped by you, the base word includes the contraction (for example: what includes what's)."])
ws.append([f"Progress: {len(answered)} / {len(first_seen)} categories answered    |    {len(unanswered)} remaining"])
ws.append(["Word / group", "Occurrences", "Split or reading (type your exact syllables)", "Split choice", "Direction(s)"])
ws.freeze_panes = "A6"
ws.auto_filter.ref = f"A5:E{5 + len(unanswered)}"
ws.sheet_view.showGridLines = False

split_validation = DataValidation(type="list", formula1='"Don\'t split,Split"', allow_blank=True)
direction_validation = DataValidation(type="list", formula1='"UP,DOWN,LEFT,RIGHT,UP + DOWN,UP + LEFT,UP + RIGHT,DOWN + LEFT,DOWN + RIGHT,LEFT + RIGHT"', allow_blank=True)
ws.add_data_validation(split_validation)
ws.add_data_validation(direction_validation)

for row, word in enumerate(unanswered, start=6):
    aliases = [x["word"] for x in occurrences if x["category"] == word and x["word"] != word]
    label = word + (" (includes " + ", ".join(dict.fromkeys(aliases)) + ")" if aliases else "")
    ws.append([label, counts[word], "", "", ""])
    split_validation.add(ws.cell(row=row, column=4))
    direction_validation.add(ws.cell(row=row, column=5))
    for col in range(1, 6):
        ws.cell(row=row, column=col).alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 30

for cell in ws[1]:
    cell.font = Font(bold=True, size=16, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="54266E")
for r in (2, 3, 4):
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    ws.cell(r, 1).alignment = Alignment(wrap_text=True, vertical="center")
    ws.cell(r, 1).font = Font(italic=(r != 4), bold=(r == 4), color="54266E")
for cell in ws[5]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="54266E")
    cell.alignment = Alignment(wrap_text=True, vertical="center")
ws.row_dimensions[1].height = 30
ws.row_dimensions[2].height = 28
ws.row_dimensions[3].height = 28
ws.row_dimensions[4].height = 25
ws.row_dimensions[5].height = 36
widths = {"A": 30, "B": 14, "C": 42, "D": 18, "E": 22}
for col, width in widths.items():
    ws.column_dimensions[col].width = width

out = ROOT / "unstuck-word-queue.xlsx"
wb.save(out)
print(json.dumps({
    "word_occurrences": len(occurrences),
    "eligible_categories": len(first_seen),
    "answered_categories": len(answered),
    "unanswered_unique": len(unanswered),
    "next_word": unanswered[0] if unanswered else None,
    "excluded_one_or_two_letter_occurrences": sum(1 for x in occurrences if x["excluded"]),
    "aliases": ALIASES
}, ensure_ascii=False))
