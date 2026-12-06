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


def find_lesson(filename):
    for folder in (ROOT / "html", ROOT):
        path = folder / filename
        if path.is_file():
            return path
    return None


def build_hub():
    paths = {key: find_lesson(name) for key, name in PAGES.items()}
    missing = [PAGES[key] for key, path in paths.items() if path is None]
    template = ROOT / "hub.html"
    if not template.is_file():
        missing.append("hub.html")
    if missing:
        st.error("배포에 필요한 HTML 파일이 빠져 있어요.")
        st.code("\n".join(missing), language="text")
        st.markdown(
            "GitHub에서 `hub.html`을 `app.py`와 같은 폴더에 올려 주세요. "
            "학습용 HTML 네 개는 그 폴더 또는 그 안의 `html/` 폴더에 "
            "파일명 그대로 올려 주세요."
        )
        st.stop()

    documents = {
        key: path.read_text(encoding="utf-8-sig") for key, path in paths.items()
    }
    payload = json.dumps(documents, ensure_ascii=False).replace("<", "\\u003c")
    return template.read_text(encoding="utf-8-sig").replace(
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
