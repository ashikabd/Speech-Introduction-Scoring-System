# **Speech Introduction Scoring System – README**

## **Overview**

This project evaluates a student's self-introduction transcript using a detailed rubric.
It returns a **score out of 100** along with a breakdown across:

* **Content & Structure (40%)**
* **Speech Rate (10%)**
* **Language & Grammar (20%)**
* **Clarity (15%)**
* **Engagement (15%)**

The scorer uses:

* **VADER** → sentiment analysis
* **TTR (Type Token Ratio)** → vocabulary richness
* **Rule-based checks** → salutation, keywords, flow, filler words
* **Keyword-based grammar penalty** (no LanguageTool, no Java required)

This project contains:

* `scorer.py` – main scoring logic
* `app.py` – FastAPI backend
* `rubric.json` – scoring configuration
* (Optional) frontend for sending transcripts & durations

---

## **1. Project Structure**

```
project
 ┣ scorer.py
 ┣ app.py
 ┣ rubric.json
 ┗ README.md
```

---

## **2. Installation**

### **Step 1 — Install Python Packages**

```bash
pip install fastapi uvicorn nltk
```

Install NLTK lexicon for VADER (done automatically in code but you can run this manually):

```bash
python -c "import nltk; nltk.download('vader_lexicon')"
```

---

## **3. Running the Server**

Start FastAPI:

```bash
uvicorn app:app --reload
```

API will run at:

```
http://127.0.0.1:8000
```

Interactive API docs:

```
http://127.0.0.1:8000/docs
```

---

## **4. API Usage**

### **POST /score**

Request:

```json
{
  "text": "Hello everyone, myself Muskan...",
  "duration_sec": 52
}
```

Response:

```json
{
  "final_score": 86.5,
  "details": {
    "salutation": 4,
    "keyword_presence": 24,
    "flow": 5,
    "speech_rate": 10,
    "grammar": 10,
    "vocab_ttr": 6,
    "filler": 15,
    "sentiment": 12
  },
  "meta": {
    "word_count": 128,
    "sentence_count": 10,
    "duration_sec": 52
  }
}
```

---

## **5. Scoring Breakdown**

### **A. Content & Structure (40%)**

Based on rubric:

| Component          | Raw Max | Description                                              |
| ------------------ | ------- | -------------------------------------------------------- |
| Salutation         | 5       | “Hello everyone”, “Good morning”, etc                    |
| Mandatory Keywords | 20      | Name, age, class/school, family, hobbies                 |
| Optional Keywords  | 10      | Goal, fun fact, strengths, etc                           |
| Flow               | 5       | Correct ordering (Salutation → Name → Details → Closing) |

Converted proportionally into 40%.

---

### **B. Speech Rate (10%)**

Based on **words per minute (WPM)**:

| WPM     | Score |
| ------- | ----- |
| >161    | 2     |
| 141–160 | 6     |
| 111–140 | 10    |
| 81–110  | 6     |
| <80     | 2     |

---

### **C. Language & Grammar (20%)**

Contains:

| Sub-metric       | Max | Method                                                                |
| ---------------- | --- | --------------------------------------------------------------------- |
| Grammar          | 10  | rule-based detection of patterns (“am going”, missing articles, etc.) |
| Vocabulary (TTR) | 10  | distinct_words / total_words                                          |

Combined → 20% weight.

---

### **D. Clarity (15%)**

Filler word rate:

| Filler % | Score |
| -------- | ----- |
| 0–3%     | 15    |
| 4–6%     | 12    |
| 7–9%     | 9     |
| 10–12%   | 6     |
| ≥13%     | 3     |

---

### **E. Engagement (15%)**

Sentiment score from VADER:

| Positivity | Score |
| ---------- | ----- |
| ≥0.9       | 15    |
| 0.7–0.89   | 12    |
| 0.5–0.69   | 9     |
| 0.3–0.49   | 6     |
| <0.3       | 3     |

---

## **6. Customizing Rubrics**

Modify **rubric.json** to adjust:

* Keyword lists
* Weightage
* Filler words
* Grammar patterns
* Salutation levels

Example snippet:

```json
{
  "salutations": {
    "excellent": ["i am excited", "feeling great"],
    "good": ["good morning", "hello everyone"],
    "normal": ["hi", "hello"]
  }
}
```

---

## **7. Notes & Limitations**

* This scorer does **not require Java**
* Grammar checking is **approximate**, not full LanguageTool
* Best suited for **school/education self-introduction scoring**
* Works offline once downloaded

---

## **8. Future Improvements**

* Add spaCy dependency parsing for better grammar scoring
* Add speech-to-text integration
* Frontend with live scoring meter
* Real ML model for sentiment & grammar
