# Birthday English

Python 3.11 이상에서 프로젝트 폴더를 열고 실행합니다.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Streamlit Community Cloud에서는 프로젝트 폴더 안의 파일과 폴더를 GitHub에 올린 뒤 진입 파일을 `app.py`로 지정합니다.

- 학습 메뉴는 `hub.html`에 있습니다. 소개 영상도 이 파일의 Introduction 영역에 추가합니다.
- Activity 1은 문단별 듣기와 쓰기, Activity 2는 생일 탐정 인터뷰입니다. 첨부 원본 파일명은 `html/` 폴더 안에 유지했습니다.
- Vocabulary 레포트는 PDF 버튼으로 열고, 인쇄 창에서 PDF로 저장합니다. 어휘 기록은 해당 브라우저에 저장됩니다.
- Activity 2에서 **말하기 시작**은 음성 인식용, **내 목소리 녹음**은 다시 듣기용입니다. 녹음과 음성 인식은 브라우저의 마이크 권한과 지원 여부에 따라 작동합니다. 배포 주소는 HTTPS를 사용합니다.
- 다른 메뉴를 열었다 돌아와도 같은 탭 안의 활동 화면은 유지됩니다. 페이지 새로고침 후에는 원본이 저장하도록 구현된 어휘 기록만 복원됩니다.
