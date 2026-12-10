# iNES Lab Website

![iNES Lab 웹사이트 — 데스크톱과 휴대폰 화면](docs/screenshots/cover.jpg)

**가천대학교 iNES 연구실 홈페이지의 백엔드를 처음부터 다시 설계한 Django 사이트입니다.** 구성원, 연구 과제, 논문, 소식을 보여 주고, 연구실 구성원 누구나 관리자 페이지에서 내용을 고칠 수 있습니다.

> 2026 · 설계·개발·운영: 신호진 (HoGenny)

이전 사이트(2023 ~ 2026, 연구실 구성원들이 만들고 이어 운영)를 직접 운영하며 겪은 문제를 바탕으로 데이터 모델, 화면 로직, 설정, 배포를 새로 만들었습니다. 화면 디자인(CSS, 템플릿 마크업)은 2026년에 직접 개편한 현재 사이트의 디자인을 그대로 옮겨 와, 방문자가 보는 모습과 주소는 바뀌지 않습니다.

## 화면

| Home | Publications | Projects |
| :---: | :---: | :---: |
| ![Home](docs/screenshots/desktop-home.jpg) | ![Publications](docs/screenshots/desktop-publications.jpg) | ![Projects](docs/screenshots/desktop-projects.jpg) |

휴대폰에서는 메뉴가 로고 아래 한 줄로 바뀌고, 태블릿에서는 데스크톱과 같은 배치에 글씨만 작아집니다.

![휴대폰 화면](docs/screenshots/mobile.jpg)

## 다시 만들면서 바꾼 점

| 이전 사이트 | 새 사이트 |
| :--- | :--- |
| 공지·수상·갤러리가 각각 다른 앱과 모델 | `Post` 하나에 구분(공지·수상·활동 사진)만 두고 사진·첨부파일 구조를 공유 |
| 논문 저자 이름 표기가 다를 때 코드에 별칭을 직접 적음 | 구성원마다 관리자 페이지에서 "논문 저자 표기"를 적으면 자동으로 연결 |
| 지도교수가 별도 모델, 공동 지도교수 표시는 코드에 이름으로 분기 | 구성원(`Person`)의 역할(교수·공동 지도교수·과정)로 통합, 학력·경력은 이력 항목으로 |
| 과제 진행 여부를 체크박스로 따로 관리 | 종료일로 자동 판단 |
| 연락처가 템플릿 여러 곳에 하드코딩 | 관리자 페이지 "연구실 연락처" 한 곳에서 관리 |
| 쓰지 않는 예전 CSS·JS 파일이 함께 남아 있음 | 실제로 쓰는 스타일시트 3개와 스크립트 2개만 |
| 예전 팀별 주소 (`/ai/...`, `/hw/...`) | 301 리다이렉트로 그대로 연결 |

## 주요 기능

- **Home:** 연구 분야, 최근 연구 과제, 논문, 공지
- **About:** 연구실 소개(Laboratory), 연락처와 지도(Location)
- **Members:** Professor · Students · Alumni 탭, HW·AI 팀 필터. 구성원마다 최근 논문·발표를 저자 이름으로 찾아 자동 표시
- **Publications:** Papers · Presentation 탭, 팀 필터, 연도별 목록
- **Projects:** 지원 기관 로고·색상 카드, 팀 필터, 과제 상세
- **News and Notices:** 공지 게시판(이전·다음 글, 사진, 첨부파일), 수상, 활동 사진
- **관리자 페이지:** 한국어 항목명, 사진 미리보기, 순서·공개 여부를 목록에서 바로 수정
- **운영:** 환경변수 설정, HTTPS 보안 설정, 업로드 확장자·용량 검사, sitemap.xml, robots.txt, 상태 확인 주소(`/health/`)

## 기술 스택

| 구분 | 사용 기술 |
| :--- | :--- |
| 백엔드 | Python 3.13, Django 5.2 LTS |
| DB | SQLite |
| 화면 | Django 템플릿, CSS, Bootstrap 4 (메뉴), 스크롤 등장 효과 스크립트 |
| 배포 | Docker (gunicorn), nginx (HTTPS) |
| 테스트 | Django TestCase |

## 구조

```
config/              설정, URL (예전 주소 리다이렉트 포함)
apps/
  core/              연구실 연락처, Home·About·Location, 업로드 검사, 예시 데이터 명령
  people/            구성원, 이력, 최근 논문 연결
  research/          연구 분야, 지원 기관, 과제
  publications/      논문·특허, 저자 매칭
  news/              공지·수상·활동 사진, 사진, 첨부파일
templates/           페이지 템플릿
static/              CSS, 스크립트, 디자인에 쓰는 사진
deploy/              컨테이너 시작 스크립트, nginx 설정
tests/               테스트
```

## 로컬 실행

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export DJANGO_DEBUG=True
python manage.py migrate
python manage.py seed_demo         # 화면 확인용 예시 데이터 (지어낸 내용)
python manage.py createsuperuser
python manage.py runserver
```

- 사이트: http://127.0.0.1:8000
- 관리자: http://127.0.0.1:8000/admin/
- 테스트: `python manage.py test tests`

## 배포

```bash
cp .env.example .env && chmod 600 .env   # 값 채우기
# ./certs/fullchain.pem, ./certs/privkey.pem 에 TLS 인증서
docker compose up -d --build
docker compose exec web python manage.py createsuperuser
```

DB는 `./data`, 업로드 파일은 `./media`에 남으므로 이 두 폴더를 백업하면 됩니다.

## 예전 사이트 내용 옮기기

예전 사이트(2023 ~ 2026)의 DB와 파일을 그대로 가져옵니다. 예전 DB는 읽기만 합니다.

```bash
python manage.py import_legacy --db /path/to/old/db.sqlite3 --files /path/to/old/labweb --dry-run   # 먼저 확인
python manage.py import_legacy --db /path/to/old/db.sqlite3 --files /path/to/old/labweb
```

- `--files`는 예전 `labweb` 폴더입니다. 그 안의 `upload/`, `static/`에서 사진과 PDF를 찾아 `media/`로 복사합니다.
- 구성원·교수님 정보와 이력, 지원 기관·과제·과제 사진, 논문(저자 별칭 포함), 공지(이미지·첨부 파일), 수상, 활동 사진을 옮깁니다.
- 과제와 공지는 예전 번호를 그대로 써서 `/projects/3/`, `/notices/2/` 같은 주소가 이어집니다.
- 내용이 이미 있으면 멈춥니다. 지우고 다시 옮길 때는 `--reset`을 붙입니다.
- Docker에서는 예전 DB와 폴더를 컨테이너에 보이게 한 뒤 `docker compose exec web python manage.py import_legacy ...`로 실행합니다.

## 사진 출처

- Publications 표지: 가천관과 조형물, 사진 가천 / [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Gachon.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (크기 조정). 출처는 Publications 페이지 맨 아래에도 표시합니다.
