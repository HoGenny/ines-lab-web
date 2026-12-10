# iNES Lab Website

**가천대학교 iNES 연구실 홈페이지를 처음부터 다시 설계해 만든 Django 사이트입니다.** 구성원, 연구 분야와 과제, 논문, 소식을 보여 주고, 연구실 구성원 누구나 관리자 페이지에서 내용을 고칠 수 있습니다.

> 2026 · 설계·개발·운영: 신호진 (HoGenny)

이전 사이트(2023 ~ 2026, 연구실 구성원들이 만들고 이어 운영)를 직접 운영하며 겪은 문제를 바탕으로, 코드를 가져오지 않고 새로 만들었습니다.

## 다시 만들면서 바꾼 점

| 이전 사이트 | 새 사이트 |
| :--- | :--- |
| HW팀·AI팀 주소가 따로 나뉨 (`/ai/...`, `/hw/...`) | 한 페이지에서 팀으로 거르기 (`?team=hw`) |
| 공지·수상·갤러리가 각각 다른 앱과 모델 | `Post` 하나에 구분(공지·수상·행사)만 두고, 갤러리는 소식 사진을 모아 보여 줌 |
| 논문 저자 이름 표기가 다를 때 코드에 별칭을 직접 적음 | 구성원마다 관리자 페이지에서 "논문 저자 표기"를 적으면 자동으로 연결 |
| 지도교수가 별도 모델 | 구성원(`Person`)의 한 역할로 통합, 학력·경력은 이력 항목으로 |
| 과제 진행 여부를 체크박스로 따로 관리 | 종료일로 자동 판단 |
| 페이지마다 다른 CSS 파일 | Tailwind CSS 하나로 통일, 모바일 대응 |
| 예전 주소 | 301 리다이렉트로 그대로 연결 (`/members/` → `/people/` 등) |

## 주요 기능

- **첫 화면:** 연구 분야, 진행 중인 과제, 최근 소식과 논문, 숫자로 보는 연구실
- **People:** 교수님, 대학원생, 학부 연구생, 졸업생 (졸업생은 현재 소속과 함께 표로)
- **Research:** 연구 분야와 과제. 팀과 진행 상태로 거르기, 과제별 상세 페이지와 관련 논문
- **Publications:** 연도별 목록, 종류·연도 필터와 검색, 구성원 이름은 굵게 표시
- **News / Gallery:** 공지·수상·행사, 사진과 첨부파일
- **관리자 페이지:** 한국어 항목명, 사진 미리보기, 순서·공개 여부를 목록에서 바로 수정
- **운영:** 환경변수 설정, HTTPS 보안 설정, 업로드 확장자·용량 검사, sitemap.xml, robots.txt, 상태 확인 주소(`/health/`)

## 기술 스택

| 구분 | 사용 기술 |
| :--- | :--- |
| 백엔드 | Python 3.13, Django 5.2 LTS |
| DB | SQLite |
| 화면 | Django 템플릿, Tailwind CSS 4, Pretendard |
| 배포 | Docker (Tailwind 빌드 + gunicorn), nginx (HTTPS) |
| 테스트 | Django TestCase |

## 구조

```
config/              설정, URL (예전 주소 리다이렉트 포함)
apps/
  core/              연구실 정보, 첫 화면·소개, 업로드 검사, 예시 데이터 명령
  people/            구성원, 이력
  research/          연구 분야, 지원 기관, 과제
  publications/      논문·특허, 저자 매칭
  news/              소식, 사진, 첨부파일, 갤러리
templates/           페이지 템플릿
static/src/main.css  Tailwind 입력 파일
deploy/              컨테이너 시작 스크립트, nginx 설정
tests/               테스트
```

## 로컬 실행

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
npm install && npm run css

export DJANGO_DEBUG=True
python manage.py migrate
python manage.py seed_demo         # 화면 확인용 예시 데이터 (지어낸 내용)
python manage.py createsuperuser
python manage.py runserver
```

- 사이트: http://127.0.0.1:8000
- 관리자: http://127.0.0.1:8000/admin/
- 화면을 고치는 동안에는 `npm run css:watch`
- 테스트: `python manage.py test tests`

## 배포

```bash
cp .env.example .env && chmod 600 .env   # 값 채우기
# ./certs/fullchain.pem, ./certs/privkey.pem 에 TLS 인증서
docker compose up -d --build
docker compose exec web python manage.py createsuperuser
```

DB는 `./data`, 업로드 파일은 `./media`에 남으므로 이 두 폴더를 백업하면 됩니다.
