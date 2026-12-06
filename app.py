import json
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
PAGES = {
    "vocabulary": "Final_vocabulary.html",
    "grammar": "Final_grammar.html",
    "activity1": "Final_Learning_Activity_2.html",
    "activity2": "Final_Learning_Activity_1.html",
}


@st.cache_data
def build_hub():
    documents = {
        key: (ROOT / "html" / filename).read_text(encoding="utf-8")
        for key, filename in PAGES.items()
    }
    payload = json.dumps(documents, ensure_ascii=False).replace("<", "\\u003c")
    return (ROOT / "hub.html").read_text(encoding="utf-8").replace(
        "__LESSON_DOCUMENTS__", payload, 1
    )


st.set_page_config(page_title="Birthday English", page_icon="🎂", layout="wide")
st.html("""
<style>
[data-testid="stHeader"], #MainMenu, footer { display: none; }
[data-testid="stAppViewContainer"] .block-container { max-width: none; padding: 0; }
</style>
""")
st.iframe(build_hub(), alt="Birthday English · 학습 메뉴와 활동")
