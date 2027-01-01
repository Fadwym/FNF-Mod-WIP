import json, re
from collections import OrderedDict, Counter
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent
source = json.loads((ROOT / "lyrics" / "unstuck-lines.json").read_text(encoding="utf-8"))
answer_data = json.loads((ROOT / "word-queue" / "answers.json").read_text(encoding="utf-8"))
answers = {a["word"]: a for a in answer_data.get("answers", [])}
token_re = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*")

occurrences = []
for segment in source["segments"]:
    for token in token_re.findall(segment["text"]):
        occurrences.append({
            "position": len(occurrences) + 1,
            "line": segment["line"],
            "kind": segment.get("kind", "main"),
            "word": token,
            "answer": answers.get(token),
            "excluded": len(token) == 2
        })

counts = Counter(x["word"] for x in occurrences)
first_seen = list(dict.fromkeys(x["word"] for x in occurrences if not x["excluded"]))
answered = [w for w in first_seen if w in answers]
unanswered = [w for w in first_seen if w not in answers]
unanswered_occurrences = sum(counts[w] for w in unanswered)
excluded_words = list(dict.fromkeys(x["word"] for x in occurrences if x["excluded"]))
excluded_occurrences = sum(1 for x in occurrences if x["excluded"])

wb = Workbook()
progress = wb.active
progress.title = "Progress"
progress.append(["Unstuck word questionnaire", "Value"])
progress.append(["Word occurrences in this lyric source", len(occurrences)])
progress.append(["Distinct eligible words (2-letter words excluded)", len(first_seen)])
progress.append(["Excluded 2-letter spellings", len(excluded_words)])
progress.append(["Excluded 2-letter occurrences", excluded_occurrences])
progress.append(["Answered exact-spelling categories", len(answered)])
progress.append(["Unanswered unique words", len(unanswered)])
progress.append(["Unanswered word occurrences", unanswered_occurrences])
progress.append(["Next unanswered word", unanswered[0] if unanswered else "Complete"])
progress.append(["Duplicate rule", "Answering one spelling hides every occurrence with that exact spelling. Matching is case-sensitive."])
progress.append(["Source", "charting/lyrics/unstuck-lines.json (user-provided BetterLyrics TTML)"])
progress.append(["Token rule", "Contractions stay together; punctuation is excluded; background vocal words are included."])

allws = wb.create_sheet("All word occurrences")
allws.append(["Position", "Lyric line", "Vocal kind", "Exact spelling", "Status", "Saved reading", "Note direction", "Raw saved answer"])
for item in occurrences:
    a=item["answer"]
    allws.append([item["position"],item["line"],item["kind"],item["word"],"Excluded (2 letters)" if item["excluded"] else ("Answered" if a else "Unanswered"),a.get("reading","") if a else "",a.get("note_direction","") if a else "",a.get("raw","") if a else ""])

queue = wb.create_sheet("Unanswered unique words")
queue.append(["Queue order", "Exact spelling", "Occurrences", "Lyric lines"])
for idx,w in enumerate(unanswered,1):
    lines=sorted({x["line"] for x in occurrences if x["word"]==w})
    queue.append([idx,w,counts[w],", ".join(map(str,lines))])

done = wb.create_sheet("Answered categories")
done.append(["Exact spelling", "Saved reading", "Note direction", "Occurrences hidden", "Raw saved answer"])
for w in answered:
    a=answers[w]
    done.append([w,a.get("reading",""),a.get("note_direction",""),counts[w],a.get("raw","")])

for ws in wb.worksheets:
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        cell.font=Font(bold=True,color="FFFFFF")
        cell.fill=PatternFill("solid",fgColor="54266E")
        cell.alignment=Alignment(wrap_text=True,vertical="center")
    for col in ws.columns:
        letter=get_column_letter(col[0].column)
        maxlen=max((len(str(c.value or "")) for c in col),default=10)
        ws.column_dimensions[letter].width=min(max(maxlen+2,12),48)
    ws.sheet_view.showGridLines=False

out=ROOT / "unstuck-word-queue.xlsx"
wb.save(out)
print(json.dumps({
    "word_occurrences":len(occurrences),
    "distinct_words":len(first_seen),
    "excluded_two_letter_spellings":excluded_words,
    "excluded_two_letter_occurrences":excluded_occurrences,
    "answered_categories":len(answered),
    "unanswered_unique":len(unanswered),
    "unanswered_occurrences":unanswered_occurrences,
    "next_word":unanswered[0] if unanswered else None,
    "answer_entries_not_in_source":[w for w in answers if w not in counts]
},ensure_ascii=False))
