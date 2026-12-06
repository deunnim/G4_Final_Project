import streamlit as st
from sqlalchemy.exc import SQLAlchemyError

from birthday_common import ROOT, database, setting, show_database_error, student_app, teacher

st.set_page_config(page_title="Birthday English", page_icon="🎂", layout="wide")
ROUTES = {
    "home": st.Page("pages/0_Home.py", title="Home", default=True),
    "introduction": st.Page("pages/1_Instruction.py", title="Instruction: How to use", url_path="instruction"),
    "vocabulary": st.Page("pages/2_Vocabulary.py", title="Vocabulary", url_path="vocabulary"),
    "grammar": st.Page("pages/3_Grammar.py", title="Grammar", url_path="grammar"),
    "activity2": st.Page("pages/4_Activity_1_Speaking.py", title="Activity 1 · Speaking", url_path="activity-1"),
    "activity1": st.Page("pages/5_Activity_2_Reading_Writing.py", title="Activity 2 · Reading & Writing", url_path="activity-2"),
    "review": st.Page("pages/6_Review.py", title="Review", url_path="review"),
}
page = st.navigation(list(ROUTES.values()), position="hidden")

# The shared component lives in the entrypoint so its lesson frames
# and background music can remain mounted during Python page changes.
page.run()
page_key, lesson = st.session_state.pop("birthday_page")

try:
    st.html("""
    <style>
    @media (max-width:760px) {
      [data-testid="stAppViewContainer"] {background-color:#fffaf4;color-scheme:light}
      [data-testid="stAppViewContainer"] :is(h1,h2,h3,p,span,label,input,button) {
        color:#302530 !important;
      }
      [data-testid="stAppViewContainer"] :is(input,button,[data-baseweb="select"]>div) {
        background-color:#fff4ec !important;
      }
      [data-testid="stAppViewContainer"] svg {color:#302530}
    }
    </style>
    """)
    engine = database(setting("DATABASE_URL").strip() or "sqlite:///" + str(ROOT / "birthday.sqlite3"))
    if st.query_params.get("teacher") == "1":
        teacher(engine)
    else:
        student_app(engine, page_key, lesson, ROUTES)
except SQLAlchemyError as error:
    show_database_error("앱 시작 또는 기록 조회", error)
