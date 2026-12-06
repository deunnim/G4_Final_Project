import csv
import hmac
import io
import os
import re
import unicodedata
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from sqlalchemy.exc import SQLAlchemyError

from storage import connect, dashboard_rows, register_student, save_snapshot, sign_in, student_snapshots

ROOT = Path(__file__).resolve().parent
BUILD_LABEL = "통합 리포트 버전 · R12"
PAGES = {
    "vocabulary": "Final_vocabulary.html",
    "grammar": "Final_grammar.html",
    "activity1": "Final_Learning_Activity_2.html",
    "activity2": "Final_Learning_Activity_1.html",
}
st.set_page_config(page_title="Birthday English", page_icon="🎂", layout="wide")


def setting(name, default=""):
    try:
        return str(st.secrets.get(name, os.getenv(name, default)))
    except FileNotFoundError:
        return os.getenv(name, default)


@st.cache_resource
def database(url):
    return connect(url)


def lessons():
    documents, missing = {}, []
    for key, filename in PAGES.items():
        path = next((folder / filename for folder in (ROOT / "html", ROOT)
                     if (folder / filename).is_file()), None)
        if path is None:
            missing.append(filename)
        else:
            documents[key] = path.read_text(encoding="utf-8-sig")
    return documents, missing


def teacher(engine):
    st.title("🎁 Birthday English · 교사용")
    password = setting("TEACHER_PASSWORD")
    if not password:
        st.info("교사용 화면을 열려면 Secrets에 TEACHER_PASSWORD를 설정해 주세요.")
        return
    if not st.session_state.get("teacher"):
        with st.form("teacher_login"):
            entered = st.text_input("교사용 비밀번호", type="password")
            submitted = st.form_submit_button("로그인")
        if submitted:
            if hmac.compare_digest(entered.encode(), password.encode()):
                st.session_state.teacher = True
                st.rerun()
            st.error("비밀번호를 확인해 주세요.")
        return
    if st.button("로그아웃"):
        st.session_state.teacher = False
        st.rerun()
    st.caption("활동별 최근 저장값입니다. 재제출한 점수는 새 기록으로 갱신됩니다.")
    rows = dashboard_rows(engine)
    groups = sorted({row["반"] for row in rows})
    selected = st.selectbox("반 필터", ["전체", *groups])
    rows = [row for row in rows if selected == "전체" or row["반"] == selected]
    if not rows:
        st.info("아직 저장된 학습 기록이 없어요.")
        return
    columns = list(dict.fromkeys(key for row in rows for key in row))
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    st.metric("학생 수", len(rows))
    st.dataframe(rows, hide_index=True)
    st.download_button("학습 기록 CSV 다운로드",
                       buffer.getvalue().encode("utf-8-sig"), "birthday-learning.csv", "text/csv")


def show_database_error(stage, error):
    original = getattr(error, "orig", None)
    code = getattr(original, "sqlstate", None) or getattr(original, "sqlite_errorname", None)
    code = code if isinstance(code, str) and re.fullmatch(r"[A-Z0-9_]{1,40}", code) else type(error).__name__
    reason = ""
    if code == "SQLITE_ERROR":
        message = str(original).lower()
        for pattern, label in (
            ("no such table", "테이블 누락"),
            ("no such column", "컬럼 누락"),
            ("has no column named", "컬럼 누락"),
            ("primary key or unique constraint", "고유 키 불일치"),
            ("foreign key mismatch", "외래 키 불일치"),
            ("syntax error", "SQL 문법 오류"),
        ):
            if pattern in message:
                reason = " · " + label
                break
    if code in {"25006", "42501"} or code.startswith("SQLITE_READONLY"):
        detail = "데이터베이스에 쓰기 권한이 없어요. PostgreSQL은 쓰기 권한이 있는 계정인지, SQLite는 서버에서 파일에 쓸 수 있는지 확인해 주세요."
    elif code.startswith(("SQLITE_BUSY", "SQLITE_LOCKED")):
        detail = "다른 요청이 데이터베이스를 사용 중이에요. 잠시 후 다시 시도해 주세요."
    elif code in {"3F000", "42P01", "42703"}:
        detail = "학습 기록 테이블 구조를 확인해 주세요."
    else:
        detail = "서버의 데이터베이스 설정을 확인해 주세요."
    st.error(f"{stage} 중 데이터베이스 오류가 발생했어요. {detail}")
    st.caption(f"진단 코드 · {code}{reason}")


def student_login(engine):
    st.html("""
    <style>
    [data-testid="stAppViewContainer"] .block-container {
        max-width: 38rem; padding: 2rem 1rem;
    }
    [data-testid="stForm"] { background: #fff; border-radius: 22px; }
    </style>
    """)
    st.title("🎁 Birthday English")
    st.caption(BUILD_LABEL)
    if st.session_state.pop("registration_finished", False):
        st.session_state.student_entry_mode = "로그인"
        st.success("가입이 완료됐어요. 방금 등록한 학번과 이름으로 로그인하세요.")
    mode = st.radio("학생 입장", ["로그인", "회원가입"],
                    horizontal=True, key="student_entry_mode")
    if mode == "회원가입":
        st.write("처음 사용하는 학생은 학번과 이름을 등록하세요.")
    else:
        st.write("가입한 학번과 이름을 입력하세요.")
    with st.form("student_entry_" + mode):
        student_id = st.text_input("학번", max_chars=24, placeholder="예: 20250008")
        raw_name = st.text_input("이름", max_chars=40, placeholder="예: 김하준")
        submitted = st.form_submit_button("가입하기" if mode == "회원가입" else "로그인",
                                          type="primary")
    if not submitted:
        return
    class_id = setting("CLASS_ID", "class-1")
    student_id = student_id.strip()
    name = unicodedata.normalize("NFC", " ".join(raw_name.split()))
    if not student_id or not name:
        st.error("학번과 이름을 모두 입력해 주세요.")
        return
    if mode == "회원가입":
        try:
            created = register_student(engine, class_id, student_id, name)
        except SQLAlchemyError as error:
            show_database_error("회원가입 저장", error)
            return
        if not created:
            st.error("이미 가입한 학번이거나 입력 형식이 잘못됐어요. 이미 가입했다면 로그인해 주세요.")
            return
        st.session_state.registration_finished = True
        st.rerun()
    try:
        authenticated = sign_in(engine, class_id, student_id, name)
    except SQLAlchemyError as error:
        show_database_error("로그인 확인", error)
        return
    if not authenticated:
        st.error("등록된 학번과 이름을 확인해 주세요. 처음이라면 회원가입부터 진행하세요.")
        return
    st.session_state.student = {"class_id": class_id, "student_id": student_id, "name": name}
    st.session_state.notice = ""
    st.rerun()


def student_app(engine):
    student = st.session_state.get("student")
    if student is None:
        student_login(engine)
        return

    documents, missing = lessons()
    if not (ROOT / "frontend" / "index.html").is_file():
        missing.append("frontend/index.html")
    if missing:
        st.error("배포에 필요한 파일을 확인해 주세요.")
        st.code("\n".join(missing), language="text")
        st.markdown(
            "GitHub에서 `frontend/index.html`과 `html/` 폴더가 "
            "`app.py`와 같은 위치에 있는지 확인해 주세요."
        )
        return

    hub = components.declare_component("birthday_hub_r12", path=str(ROOT / "frontend"))

    st.html("""
    <style>
    [data-testid="stHeader"], #MainMenu, footer { display: none; }
    [data-testid="stAppViewContainer"] .block-container { max-width: none; padding: 0; }
    iframe[title$="birthday_hub_r12"] { display:block; width:100%; border:0; }
    </style>
    """)
    event = hub(documents=documents, student=student,
                saved_metrics=student_snapshots(engine, student),
                notice=st.session_state.get("notice", ""),
                acknowledged=st.session_state.get("event_id"),
                key="birthday_main_r12", default=None)
    if not isinstance(event, dict) or event.get("id") == st.session_state.get("event_id"):
        return
    event_id = event.get("id")
    if not isinstance(event_id, str) or len(event_id) > 80:
        return
    st.session_state.event_id = event_id
    action = event.get("action")
    st.session_state.notice = ""
    try:
        if action in ("save", "logout"):
            snapshots = event.get("snapshots")
            if isinstance(snapshots, dict):
                for page in PAGES:
                    if page in snapshots:
                        save_snapshot(engine, student, page, snapshots[page])
            if action == "logout":
                st.session_state.pop("student", None)
    except SQLAlchemyError:
        st.session_state.notice = "기록을 저장하지 못했어요. 잠시 후 다시 시도해 주세요."
    st.rerun()


try:
    engine = database(setting("DATABASE_URL").strip() or "sqlite:///" + str(ROOT / "birthday.sqlite3"))
    if st.query_params.get("teacher") == "1":
        teacher(engine)
    else:
        student_app(engine)
except SQLAlchemyError as error:
    show_database_error("앱 시작 또는 기록 조회", error)
