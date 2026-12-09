import streamlit as st

from birthday_common import PAGE_FILES

st.set_page_config(page_title="Birthday English", page_icon="🎂", layout="wide")
ROUTES = {
    "home": st.Page(PAGE_FILES["home"], title="Home", default=True),
    "introduction": st.Page(PAGE_FILES["introduction"], title="Instruction: How to use", url_path="instruction"),
    "vocabulary": st.Page(PAGE_FILES["vocabulary"], title="Vocabulary", url_path="vocabulary"),
    "grammar": st.Page(PAGE_FILES["grammar"], title="Grammar", url_path="grammar"),
    "activity2": st.Page(PAGE_FILES["activity2"], title="Activity 1 · Speaking", url_path="activity-1"),
    "activity1": st.Page(PAGE_FILES["activity1"], title="Activity 2 · Reading & Writing", url_path="activity-2"),
    "review": st.Page(PAGE_FILES["review"], title="Review", url_path="review"),
}
st.navigation(list(ROUTES.values()), position="hidden").run()
