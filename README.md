# Birthday English

세계의 생일 풍습을 주제로 어휘, 문법, 말하기, 읽기와 쓰기를 연습하는 Streamlit 앱입니다.

## 페이지 구성

| 메뉴 | Python 페이지 |
| --- | --- |
| Home | `pages/0_Home.py` |
| Instruction | `pages/1_Instruction.py` |
| Vocabulary | `pages/2_Vocabulary.py` |
| Grammar | `pages/3_Grammar.py` |
| Activity 1 · Speaking | `pages/4_Activity_1_Speaking.py` |
| Activity 2 · Reading & Writing | `pages/5_Activity_2_Reading_Writing.py` |
| Review | `pages/6_Review.py` |

`app.py`가 위 파일을 Streamlit 페이지로 등록합니다. 공통 로그인, 데이터 저장, PDF 생성은 `birthday_common.py`에 있고, 메뉴 디자인과 활동 화면은 각각 `frontend/`와 `lessons/`에 있습니다. 기존 학생 학습 기록과 호환되도록 내부 저장 키를 유지했습니다. Activity 1(Speaking)의 저장 키는 `activity2`, Activity 2(Reading & Writing)의 저장 키는 `activity1`입니다.

## GitHub 및 Streamlit 배포

1. ZIP을 풀고 `app.py`, `pages/`, `frontend/`, `lessons/`, `.streamlit/config.toml`을 포함한 모든 파일을 폴더 구조 그대로 레포지토리 루트에 올립니다.
2. Streamlit의 Main file path에 루트의 `app.py`를 지정합니다. 로그인 후 홈 화면의 메뉴로 이동합니다.
3. 기존 배포를 업데이트한다면 Streamlit Secrets의 `DATABASE_URL`, `CLASS_ID`, `TEACHER_PASSWORD` 설정을 계속 사용합니다. 기록은 기존 설정이 가리키는 데이터베이스에서 읽습니다. `DATABASE_URL`이 비어 있으면 앱 폴더에 로컬 SQLite 파일을 생성합니다.

로컬에서 실행하려면 아래 명령을 사용합니다.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Activity 2에서 글을 입력하고 **내 글을 PDF로 만들기**를 누르면 **내 글 PDF 저장** 버튼이 표시됩니다.
