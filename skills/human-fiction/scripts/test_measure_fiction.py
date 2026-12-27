"""python test_measure_fiction.py"""
import unittest
import measure_fiction as M


def found(text, name):
    return sum(x["times"] for x in M.measure(text)["constructions"] if name in x["name"])


class Dialogue(unittest.TestCase):
    def test_quote_styles(self):
        for text in ('"Where were you?" Ana asked.\n\n"Out," said Ben. "It\'s late."\n\n"I know what time it is," Ana said.',
                     "'Where were you?' Ana asked.\n\n'Out,' said Ben. 'It's late.'\n\n'I know what time it is,' Ana said.",
                     "“Where were you?” Ana asked.\n\n“Out,” said Ben. “It’s late.”\n\n“I know what time it is,” Ana said.",
                     "— Where were you? — Ana asked.\n\n— Out — said Ben. — It's late.\n\n— I know what time it is — Ana said.",
                     "Ana (cold): \"[flatly] Where were you?\"\nBen: \"Out. It's late.\"\nAna: \"I know what time it is.\"\nBen: \"Good.\""):
            d = M.measure(text)["dialogue"]
            who = {p["name"]: p["lines"] for p in d["people"]}
            self.assertGreaterEqual(d["turns"], 3, text)
            self.assertEqual(who.get("Ana"), 2, text)
            self.assertIn("Ben", who, text)

    def test_apostrophes_are_not_quotes(self):
        self.assertIsNone(M.measure("The dog's bowl was empty. It wasn't there yesterday, and the neighbors' cat had gone too.")["dialogue"])

    def test_a_quoted_word_is_not_a_line(self):
        self.assertIsNone(M.measure('The sign said "open" in red letters, and the door was locked all the same.')["dialogue"])

    def test_cut_off_lines(self):
        d = M.measure('"I thought you—"\n\n"You thought wrong."')["dialogue"]
        self.assertEqual(d["cut_off_%"], 50)

    def test_contractions(self):
        self.assertEqual(M.measure('"I am here. I do not care."')["dialogue"]["contracted_%"], 0)
        self.assertEqual(M.measure('"I\'m here. I don\'t care."')["dialogue"]["contracted_%"], 100)


class Habits(unittest.TestCase):
    def test_each_habit_is_caught(self):
        for text, name in (("It wasn't fear. It was something older than that.", "staged negation"),
                           ("Something had shifted in the room that night.", "something"),
                           ("One second. Two. The door stayed shut.", "chopped counting"),
                           ("The house was quiet. Too quiet for a Sunday.", "echo"),
                           ("He let out a breath he didn't know he was holding.", "body"),
                           ("Silence stretched between them for the whole drive.", "silence"),
                           ("She put down the cup, her hands shaking with age.", "trailing"),
                           ("No one laughed at the table that evening.", "no one")):
            self.assertGreaterEqual(found(text, name), 1, text)

    def test_plain_prose_is_left_alone(self):
        text = ("Ivor put his father's radio on the usual station and left the room. The dog followed him as far as the stairs. "
                "On Tuesday the man from the council came about the drains and stayed for tea.")
        self.assertEqual(M.measure(text)["constructions"], [])

    def test_bursts_and_closes(self):
        r = M.measure("He waited by the door for the bus to come round the corner again. Nothing. No bus. Not yet.")
        self.assertEqual(len(r["rhythm"]["short_bursts"]), 1)
        self.assertEqual(len(r["short_closes"]), 1)


if __name__ == "__main__":
    unittest.main()
