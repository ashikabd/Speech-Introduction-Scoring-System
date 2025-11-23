import json
import streamlit as st
from scorer import Scorer

st.set_page_config(
    page_title="AI Speech Scorer",
    layout="wide"
)

st.title("AI Speech Scorer — Self-Introduction Evaluator")
st.info("Paste your transcript or upload a .txt file. Enter the duration of the speech for accurate WPM scoring.")

# -------------------------------------------------------
# INPUTS
# -------------------------------------------------------
col1, col2 = st.columns([2, 1])

with col1:
    transcript = st.text_area(
        "Transcript",
        height=280,
        placeholder="Hello everyone, my name is..."
    )

    uploaded = st.file_uploader("Upload .txt file", type=["txt"])
    if uploaded and not transcript:
        transcript = uploaded.read().decode("utf-8", errors="ignore")

with col2:
    st.header("Options")
    duration_sec = st.number_input(
        "Speech duration (in seconds)",
        min_value=5,
        max_value=500,
        value=60
    )

    st.caption("Duration is needed to compute words-per-minute (WPM).")

# -------------------------------------------------------
# SCORING
# -------------------------------------------------------
if st.button("Score"):
    if not transcript or transcript.strip() == "":
        st.error("Please paste a transcript or upload a file.")
        st.stop()

    if len(transcript) > 15000:
        st.warning("Transcript is too long (>15k characters). Consider shortening it.")

    with st.spinner("Scoring…"):
        try:
            scorer = Scorer(rubric=None)  # rubric is embedded inside Scorer
            results = scorer.analyze(transcript, duration_sec=duration_sec)
        except Exception as e:
            st.error(f"Error during scoring: {e}")
            st.stop()

    # -------------------------------------------------------
    # DISPLAY FINAL SCORE
    # -------------------------------------------------------
    st.success(f"Final Score: **{results['final_score']} / 100**")
    st.metric("Overall Score", f"{results['final_score']} / 100")

    st.markdown("---")
    st.header("Detailed Rubric Scores")

    d = results["details"]

    # --------------------------
    # Content & Structure Section
    # --------------------------
    with st.expander("📘 Content & Structure"):
        st.write(f"**Salutation:** {d['salutation']} / 5")
        st.write(f"**Keyword Presence:** {d['keyword_presence']} / 30")
        st.write(f"**Flow / Order:** {d['flow']} / 5")

    # --------------------------
    # Speech Rate
    # --------------------------
    with st.expander("📗 Speech Rate"):
        st.write(f"**Speech Rate Score:** {d['speech_rate']} / 10")
        st.write(f"Duration: {results['meta']['duration_sec']} sec")
        st.write(f"Word Count: {results['meta']['word_count']}")

    # --------------------------
    # Grammar + Vocabulary
    # --------------------------
    with st.expander("📙 Grammar & Vocabulary"):
        st.write(f"**Grammar Score:** {d['grammar']} / 10")
        st.write(f"**Vocabulary Richness (TTR):** {d['vocab_ttr']} / 10")

    # --------------------------
    # Clarity
    # --------------------------
    with st.expander("📕 Clarity"):
        st.write(f"**Filler Word Score:** {d['filler']} / 15")

    # --------------------------
    # Engagement
    # --------------------------
    with st.expander("💬 Engagement"):
        st.write(f"**Sentiment Score:** {d['sentiment']} / 15")

    # --------------------------
    # Metadata
    # --------------------------
    st.subheader("Transcript Metadata")
    st.json(results["meta"])

    # --------------------------
    # Download JSON
    # --------------------------
    st.markdown("---")
    st.write("### Download Results")
    st.download_button(
        "Download JSON Report",
        json.dumps(results, indent=2),
        file_name="speech_score_results.json",
        mime="application/json"
    )
