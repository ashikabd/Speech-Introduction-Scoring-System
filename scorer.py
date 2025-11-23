import re
import math
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer

nltk.download('vader_lexicon', quiet=True)


class Scorer:

    def __init__(self, rubric: dict):
        self.rubric = rubric

        self.vader = SentimentIntensityAnalyzer()

        self.filler_words = set([
            "um", "uh", "like", "you know", "so", "actually", "basically",
            "right", "i mean", "well", "kinda", "sort of", "okay", "hmm", "ah"
        ])

        # Weights from rubric
        self.weights = {
            "content": 40,
            "speech_rate": 10,
            "grammar": 20,
            "clarity": 15,
            "engagement": 15
        }

    # ---------------------------------------------
    # Basic utilities
    # ---------------------------------------------
    def get_word_count(self, text):
        return len(re.findall(r"\b\w+\b", text))

    def get_sentences(self, text):
        return [s for s in re.split(r"[.!?]+", text) if s.strip()]

    # ---------------------------------------------
    # TTR Vocabulary Score
    # ---------------------------------------------
    def ttr_score(self, text):
        words = re.findall(r"\b\w+\b", text.lower())
        if not words:
            return 0
        distinct = len(set(words))
        ttr = distinct / len(words)

        if ttr >= 0.90: return 10
        if ttr >= 0.70: return 8
        if ttr >= 0.50: return 6
        if ttr >= 0.30: return 4
        return 2

    # ---------------------------------------------
    # Content & Structure
    # ---------------------------------------------
    def salutation_score(self, text):
        t = text.lower()

        excellent = ["i am excited", "feeling great", "glad to introduce"]
        good = ["good morning", "good afternoon", "good evening", "good day", "hello everyone"]
        normal = ["hi ", "hello "]

        if any(x in t for x in excellent): return 5
        if any(x in t for x in good): return 4
        if any(x in t for x in normal): return 2
        return 0

    def keyword_presence_score(self, text):
        t = text.lower()

        must_have = [
            ("name", ["my name is", "i am", "myself"]),
            ("age", ["years old"]),
            ("school_class", ["class", "school"]),
            ("family", ["family", "mother", "father", "parents"]),
            ("hobby", ["hobby", "like to", "enjoy", "playing"]),
        ]

        good_to_have = [
            ("about_family", ["kind", "loving", "soft spoken"]),
            ("origin", ["i am from"]),
            ("ambition", ["goal", "dream", "ambition"]),
            ("unique", ["fun fact", "interesting", "unique"]),
            ("achievement", ["achievement", "strength"])
        ]

        must_score = 0
        for _, keys in must_have:
            if any(k in t for k in keys):
                must_score += 4

        good_score = 0
        for _, keys in good_to_have:
            if any(k in t for k in keys):
                good_score += 2

        return min(must_score, 20) + min(good_score, 10)

    def flow_score(self, text):
        t = text.lower()

        order = [
            ["hi", "hello", "good"],
            ["my name", "myself", "i am"],
            ["years old", "class", "school"],
            ["hobby", "fun fact", "unique"],
            ["thank you"]
        ]

        last_pos = -1
        ok = True

        for group in order:
            pos = min([t.find(k) for k in group if k in t] or [None])
            if pos is not None:
                if pos < last_pos:
                    ok = False
                last_pos = pos

        return 5 if ok else 0

    # ---------------------------------------------
    # Speech Rate
    # ---------------------------------------------
    def speech_rate_score(self, words, duration_sec):
        if duration_sec <= 0:
            return 6

        wpm = (words / duration_sec) * 60

        if wpm > 161: return 2
        if wpm >= 141: return 6
        if wpm >= 111: return 10
        if wpm >= 81: return 6
        return 2

    # ---------------------------------------------
    # Custom Grammar Checker (NO language tool)
    # ---------------------------------------------
    def basic_grammar_errors(self, text):
        errors = 0
        words = text.split()

        # Repeated words
        for i in range(len(words) - 1):
            if words[i].lower() == words[i+1].lower():
                errors += 1

        # Sentence capitalization
        sentences = [s.strip() for s in text.split(".") if s.strip()]
        for s in sentences:
            if len(s) > 0 and not s[0].isupper():
                errors += 1

        # Simple subject–verb mismatches
        bad_patterns = [
            "he go", "she go", "i goes", "they is", "we is", "you was"
        ]
        for bp in bad_patterns:
            if bp in text.lower():
                errors += 1

        # Missing punctuation at the end
        if not text.strip().endswith((".", "!", "?")):
            errors += 1

        return errors

    def grammar_score(self, text, words):
        if words == 0:
            return 10

        errors = self.basic_grammar_errors(text)
        errors_per_100 = errors / max(words / 100, 1)

        ratio = 1 - min(errors_per_100 / 10, 1)

        if ratio > 0.9: return 10
        if ratio > 0.7: return 8
        if ratio > 0.5: return 6
        if ratio > 0.3: return 4
        return 2

    # ---------------------------------------------
    # Clarity – Filler Words
    # ---------------------------------------------
    def filler_score(self, text, words):
        if words == 0:
            return 15

        text_words = text.lower().split()
        filler_count = sum(1 for w in text_words if w in self.filler_words)
        rate = (filler_count / words) * 100

        if rate <= 3: return 15
        if rate <= 6: return 12
        if rate <= 9: return 9
        if rate <= 12: return 6
        return 3

    # ---------------------------------------------
    # Engagement – Sentiment
    # ---------------------------------------------
    def sentiment_score(self, text):
        pos = self.vader.polarity_scores(text)["pos"]

        if pos >= 0.9: return 15
        if pos >= 0.7: return 12
        if pos >= 0.5: return 9
        if pos >= 0.3: return 6
        return 3

    # ---------------------------------------------
    # MAIN ANALYSIS
    # ---------------------------------------------
    def analyze(self, text, duration_sec=60):
        wc = self.get_word_count(text)
        sentences = self.get_sentences(text)

        sal = self.salutation_score(text)
        keyw = self.keyword_presence_score(text)
        flow = self.flow_score(text)

        speech = self.speech_rate_score(wc, duration_sec)
        grammar = self.grammar_score(text, wc)
        vocab = self.ttr_score(text)
        filler = self.filler_score(text, wc)
        sentiment = self.sentiment_score(text)

        content_raw = sal + keyw + flow  # max 30
        content_total = (content_raw / 30) * self.weights["content"]

        final_score = (
            content_total +
            (speech / 10) * self.weights["speech_rate"] +
            ((grammar + vocab) / 20) * self.weights["grammar"] +
            (filler / 15) * self.weights["clarity"] +
            (sentiment / 15) * self.weights["engagement"]
        )

        return {
            "final_score": round(final_score, 2),
            "details": {
                "salutation": sal,
                "keyword_presence": keyw,
                "flow": flow,
                "speech_rate": speech,
                "grammar": grammar,
                "vocab_ttr": vocab,
                "filler": filler,
                "sentiment": sentiment
            },
            "meta": {
                "word_count": wc,
                "sentence_count": len(sentences),
                "duration_sec": duration_sec
            }
        }
