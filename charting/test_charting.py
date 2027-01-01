import unittest
from pathlib import Path
import tempfile

import chart_from_syllables as c

TABLE = c.load_map(c.HERE / "sound_map.json")
L, D, U, R = 0, 1, 2, 3
# The user's two-direction sounds. Change this only when the user changes the mapping.
CHORDS = {"bu": {U, D}, "ui": {D, R}, "um": {D, R}, "mu": {D, L},
          "oy": {D, R}, "oi": {D, R}}
# The user's lists, round by round (two-direction sounds are in CHORDS).
SINGLE = {
    U: "a ah aa ay ai ar an am ba ka ma ta sa ra wa ja cha da na ha ya aw",
    D: "o oh oo oa ou ow or on om bo ko mo to so ro u uh uu you yu yoo ue un ku pu gu fu ju zu jo chu tsu wo go do nu no ho yo ru",
    L: "eh ei en em ke we ge te.ja de ne he re.ja er",
    R: "e ee ea i ie be me te.en se re.en igh eye y ai.time in im bi ki mi ti si ri yi ji chi shi wi gi ni hi",
}

def run(text, japanese=False):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "s.txt"
        f.write_text(text, encoding="utf-8")
        return c.build(f, TABLE, japanese)

class Mapping(unittest.TestCase):
    def test_every_sound(self):
        expected = {s: [{lane}] for lane, words in SINGLE.items() for s in words.split()}
        expected.update({s: [lanes] for s, lanes in CHORDS.items()})
        for consonant in "kgnhbpmr":
            for vowel, lane in (("a", U), ("u", D), ("o", D)):
                expected[f"{consonant}y{vowel}"] = [{R}, {lane}]
        self.assertEqual(TABLE, expected)

    def test_chords_hit_both_characters(self):
        for sound, lanes in CHORDS.items():
            notes = run(f"1.0 {sound}")["notes"]
            self.assertEqual({n["d"] for n in notes}, lanes | {x + 4 for x in lanes}, sound)

    def test_split_syllable_is_two_notes_in_order(self):
        notes = run("1.0-1.5 nya")["notes"]
        self.assertEqual([(n["t"], n["d"], n.get("l")) for n in notes],
                         [(1000, R, None), (1000, R + 4, None), (1120, U, 380), (1120, U + 4, 380)])

    def test_japanese_words_expand_to_mora_notes(self):
        want = {
            "mayoi": [{U}, {D}, {R}],
            "mushin": [{D}, {R}, {R}],
            "kono": [{D}, {D}],
            "tsuite": [{D}, {R}, {L}],
            "kagome": [{U}, {D}, {L}],
            "yaranakya": [{U}, {U}, {U}, {U}],
            "n": [{D}],
        }
        for sound, lanes in want.items():
            result = run(f"1.0 {sound}", japanese=True)
            actual = [n["d"] % 4 for n in result["notes"] if n["d"] < 4]
            self.assertEqual(actual, [next(iter(x)) for x in lanes], sound)
            self.assertEqual(len(result["notes"]), len(lanes) * 2, sound)
            self.assertEqual(result["unknown"], {}, sound)
        self.assertEqual(len(run("1.0 kya", japanese=True)["notes"]), 2)

    def test_unassigned_and_ambiguous_are_reported(self):
        for sound in ("ga", "n", "nn", "th", "te", "re"):
            r = run(f"1.0 {sound}")
            self.assertIn(sound, r["unknown"])
            self.assertEqual(r["notes"], [])

    def test_hold_draft_and_missing_time(self):
        r = run("~1.5-2.2 bu\n? ka")
        self.assertEqual({n["l"] for n in r["notes"]}, {700})
        self.assertEqual((r["drafts"], r["untimed"]), (1, [2]))

    def test_chart_settings(self):
        chart = c.to_chart(run("1:02.5 ka")["notes"])
        self.assertEqual(chart["scrollSpeed"], {"hard": 2.0})
        self.assertEqual(list(chart["notes"]), ["hard"])
        self.assertEqual(chart["notes"]["hard"], [{"t": 62500, "d": 2}, {"t": 62500, "d": 6}])

    def test_too_close_is_an_error(self):
        self.assertTrue(run("1.0 ka\n1.05 a")["errors"])

if __name__ == "__main__":
    unittest.main()
