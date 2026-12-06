# Birthday English

## 실행

Python 3.11 이상에서 프로젝트 폴더를 열고 실행합니다.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

GitHub에는 이 폴더의 내용 전체를 올립니다. `frontend/`, `html/` 및
`.streamlit/config.toml`의 폴더 구조를 유지합니다. Streamlit Community Cloud 실행 파일은
`app.py`입니다.

## 교사 설정

Community Cloud의 앱 Secrets에 아래 값을 설정합니다. 로컬에서는 같은 내용을
`.streamlit/secrets.toml`에 저장할 수 있습니다. 실제 값은 GitHub에 올리지 않습니다.

```toml
CLASS_ID = "g4"
TEACHER_PASSWORD = "교사만-사용할-별도의-비밀번호"
# 배포 후 지속 저장을 하려면 아래 값을 실제 관리형 PostgreSQL URL로 설정하세요.
# DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/DBNAME?sslmode=require"
```

- 학생은 홈의 회원가입에서 학번과 이름을 등록하고, 로그인에서 같은 정보를 입력합니다.
  이미 학번과 이름을 등록한 학생은 바로 로그인할 수 있습니다. 이 입장 방식은 본인 확인을 제공하지 않습니다.
  기존 기록은 반과 학번을 기준으로 유지됩니다.
- 교사는 앱 주소 뒤에 `?teacher=1`을 붙여 별도 비밀번호로 로그인합니다.
  반을 선택하고 학생별 기록을 조회하거나 CSV로 내려받을 수 있습니다.
- 학생별로 어휘 문항 수·정답·복습·시간, 문법 영역별 점수, Reading 점수,
  Writing 진행 여부, 완료한 인터뷰 수를 기록합니다. 활동 내 최신 저장값이며
  학생 답안 원문, 음성 및 음성 인식 결과는 교사용 데이터베이스에 저장하지 않습니다.
- 기록은 메뉴 이동, 일정 간격 및 로그아웃 때 저장됩니다. 탭을 바로 닫기 전에는
  메뉴를 이동하거나 로그아웃해 저장할 시간을 주세요. 이 기록은 수업 피드백용입니다.
- `DATABASE_URL`이 없으면 서버의 `birthday.sqlite3`에 저장합니다. 클라우드에서
  앱이 재시작·재배포되어도 기록을 유지하려면 외부 PostgreSQL을 연결하세요.
- 기존 어휘 브라우저 기록은 계정 없는 별도 기록입니다. 이번 버전부터 학생별
  브라우저 키를 사용합니다. 다른 기기에서는 교사가 서버의 요약을 볼 수 있지만,
  학생 화면의 개별 어휘 기록 및 이어하기 상태는 브라우저에 남습니다.

## 콘텐츠 편집

- 홈과 메뉴는 `frontend/index.html`에 있습니다. 소개 영상은 이 파일의
  Introduction 영역에 추가합니다.
- Activity 1은 생일 탐정 인터뷰, Activity 2는 문단별 듣기와 쓰기입니다.
  첨부 당시 파일명은 `html/` 폴더 안에 유지했습니다.
- Vocabulary 레포트에서 PDF 버튼을 누르고 인쇄 창에서 PDF로 저장합니다.
- Activity 2에서 **말하기 시작**은 음성 인식용, **내 목소리 녹음**은 다시 듣기용입니다.
  배포 주소에서는 HTTPS와 브라우저 마이크 권한이 필요합니다.

- Review에는 네 활동의 복습 자료와 로그인한 학생의 저장된 요약 기록을 표시합니다.
