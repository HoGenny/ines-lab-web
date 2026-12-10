"""화면 확인용 예시 데이터. 사람 이름과 논문은 모두 지어낸 것이다.

    python manage.py seed_demo          # 비어 있을 때만 넣는다
    python manage.py seed_demo --reset  # 기존 내용을 지우고 다시 넣는다
"""

from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.models import LabInfo
from apps.news.models import Post
from apps.people.models import Person, ProfileEntry
from apps.publications.models import Publication
from apps.research.models import FundingAgency, Project, ResearchArea

PEOPLE = [
    # name, name_ko, role, status, team, interests, start, end, now
    ("Alex Kim", "김알렉스", "professor", "current", "", "Bioelectronics, Neural interfaces, Integrated circuits", 2018, None, ""),
    ("Jiwoo Han", "한지우", "phd", "current", "hw", "Neural stimulator IC, Low-power circuits", 2021, None, ""),
    ("Minseo Park", "박민서", "ms", "current", "ai", "Computer vision, Medical AI", 2024, None, ""),
    ("Daniel Lee", "이다니엘", "ms", "current", "hw", "Wireless power transfer, Telemetry", 2025, None, ""),
    ("Seoyeon Choi", "최서연", "bs_ms", "current", "ai", "Speech processing, Sound localization", 2025, None, ""),
    ("Hyun Jung", "정현", "bs_ms", "current", "hw", "Nanopore sensing, Analog front-end", 2026, None, ""),
    ("Yuna Song", "송유나", "undergrad", "current", "ai", "Deep learning, Behavior analysis", 2026, None, ""),
    ("Taeho Kang", "강태호", "undergrad", "current", "hw", "PCB design, Embedded systems", 2026, None, ""),
    ("Sujin Yoon", "윤수진", "ms", "alumni", "hw", "", 2020, 2022, "Samsung Electronics"),
    ("Kevin Oh", "오케빈", "ms", "alumni", "ai", "", 2021, 2023, "Naver"),
]

AREAS = [
    ("Neural Interface Circuits", "hw", "뇌·척수·망막과 통신하는 저전력 자극·기록 집적회로를 설계합니다."),
    ("Wireless Biomedical Systems", "hw", "몸 안에 넣는 기기를 위한 무선 전력 전송과 데이터 통신을 연구합니다."),
    ("Nanopore Biosensing", "hw", "단일 분자를 읽어 내는 나노포어 센서와 초저잡음 증폭기를 만듭니다."),
    ("Medical AI", "ai", "영상·생체 신호에서 질환과 회복 정도를 판단하는 딥러닝 모델을 개발합니다."),
    ("Audio & Speech AI", "ai", "마이크 배열과 딥러닝으로 소리의 위치를 찾고 음성을 이해합니다."),
    ("Neuromorphic Vision", "ai", "생물의 시각처럼 변화만 감지하는 이미지 센서와 처리 기법을 연구합니다."),
]

PROJECTS = [
    ("Wireless artificial retina chip", "hw", "시각 장애인을 위한 무선 인공 망막 칩 개발", date(2024, 3, 1), None, 0, [0, 1]),
    ("AI-based rehabilitation assessment", "ai", "척수 손상 동물 모델의 보행을 영상으로 분석해 회복 정도를 자동 평가", date(2025, 4, 1), None, 1, [3]),
    ("Microphone-array sound localization", "ai", "소형 마이크 배열과 딥러닝으로 실내 음원 위치 추정", date(2025, 9, 1), None, 1, [4]),
    ("Protein nanopore readout amplifier", "hw", "단백질 나노포어 신호를 위한 저잡음 전류 증폭기", date(2022, 5, 1), date(2025, 2, 28), 0, [2]),
    ("Neuromorphic image sensor SoC", "hw", "이벤트 기반 이미지 센서와 처리 회로를 한 칩에 통합", date(2023, 6, 1), date(2025, 12, 31), 2, [5]),
]

PUBLICATIONS = [
    ("journal", "A 16-channel biphasic stimulator with charge balancing for retinal prostheses", "Jiwoo Han, Daniel Lee, Alex Kim", "IEEE Transactions on Biomedical Circuits and Systems", date(2026, 6, 1), False),
    ("conference", "Markerless gait scoring of spinal-cord-injured animals using pose estimation", "Minseo Park, Yuna Song, Alex Kim", "IEEE EMBC", date(2026, 7, 15), False),
    ("conference", "Design of a compact inductive link for implantable telemetry", "Daniel Lee, Jiwoo Han, Alex Kim", "대한전자공학회 하계학술대회", date(2026, 6, 25), True),
    ("journal", "Low-noise transimpedance amplifier for protein nanopore sensing", "Hyun Jung, Sujin Yoon, Alex Kim", "Sensors", date(2025, 3, 10), False),
    ("conference", "Lightweight sound event localization with a four-microphone array", "Seoyeon Choi, Kevin Oh, Alex Kim", "ICASSP", date(2025, 4, 6), False),
    ("patent", "Wireless neural stimulation device and method", "Alex Kim, Jiwoo Han", "KR Patent 10-2025-0000000", date(2025, 11, 1), True),
    ("journal", "Event-driven readout architecture for neuromorphic vision sensors", "Sujin Yoon, Alex Kim", "IEEE Sensors Journal", date(2023, 9, 1), False),
]

POSTS = [
    ("award", "Best Paper Award at the IEIE Summer Conference", date(2026, 6, 27), "하계학술대회에서 무선 텔레메트리 연구로 우수논문상을 받았습니다.", [3]),
    ("event", "Lab visit to a partner research institute", date(2026, 5, 14), "협력 연구기관을 방문해 공동 연구 계획을 논의했습니다.", [0, 1]),
    ("notice", "Recruiting M.S. and Ph.D. students for 2027", date(2026, 11, 2), "2027년 전기 대학원생을 모집합니다. 관심 있는 학생은 이메일로 연락 주세요.", []),
    ("event", "iNES Lab workshop 2026", date(2026, 8, 20), "여름 워크숍에서 한 해 연구를 돌아보고 계획을 세웠습니다.", []),
]


class Command(BaseCommand):
    help = "화면 확인용 예시 데이터를 넣습니다 (지어낸 데이터)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="기존 내용을 지우고 다시 넣습니다.")

    @transaction.atomic
    def handle(self, *args, reset=False, **options):
        if reset:
            for model in (Post, Publication, Project, FundingAgency, ResearchArea, Person):
                model.objects.all().delete()
        elif Person.objects.exists():
            self.stdout.write("이미 데이터가 있어 건너뜁니다. 다시 넣으려면 --reset")
            return

        lab = LabInfo.load()
        lab.tagline = "회로, 센서, 인공지능을 연결해 의료와 일상에 쓰이는 지능형 시스템을 만듭니다."
        lab.intro = (
            "iNES Lab은 전자공학, 의생명공학, 인공지능을 함께 연구합니다.\n\n"
            "하드웨어팀은 신경 자극·기록 회로, 무선 전력 전송, 나노포어 센서를 설계하고, "
            "AI팀은 의료 영상과 생체 신호, 소리를 이해하는 모델을 만듭니다. "
            "두 팀이 함께 회로에서 알고리즘까지 이어지는 하나의 시스템을 완성하는 것이 목표입니다."
        )
        lab.address = "1342 Seongnam-daero, Sujeong-gu, Seongnam-si, Gyeonggi-do, Korea"
        lab.room = "IT College, Room 000"
        lab.email = "lab@example.com"
        lab.save()

        people = []
        for i, (name, ko, role, status, team, interests, start, end, now) in enumerate(PEOPLE):
            people.append(Person.objects.create(
                name=name, name_ko=ko, role=role, status=status, team=team, interests=interests,
                start_year=start, end_year=end, current_position=now, order=i,
                department="Department of Biomedical Engineering",
                email=f"{name.split()[0].lower()}@example.com",
                title="Associate Professor" if role == "professor" else "",
            ))
        prof = people[0]
        prof.bio = "생체 신호와 전자 회로가 만나는 지점을 연구합니다. 신경 인터페이스, 무선 의료기기, 지능형 센서 시스템을 주로 다룹니다."
        prof.save()
        for i, (kind, period, text) in enumerate([
            ("education", "2008 – 2013", "Ph.D., Electrical Engineering, Example University"),
            ("education", "2004 – 2008", "B.S., Electronic Engineering, Example University"),
            ("career", "2018 – present", "Associate Professor, Gachon University"),
            ("career", "2014 – 2018", "Senior Engineer, Example Semiconductor"),
        ]):
            ProfileEntry.objects.create(person=prof, kind=kind, period=period, description=text, order=i)

        areas = [ResearchArea.objects.create(title=t, team=team, summary=s, order=i) for i, (t, team, s) in enumerate(AREAS)]
        agencies = [
            FundingAgency.objects.create(short_name="NRF", name="한국연구재단"),
            FundingAgency.objects.create(short_name="IITP", name="정보통신기획평가원"),
            FundingAgency.objects.create(short_name="KEIT", name="한국산업기술평가관리원"),
        ]
        projects = []
        for title, team, summary, start, end, agency, area_idx in PROJECTS:
            project = Project.objects.create(
                title=title, team=team, summary=summary, start_date=start, end_date=end,
                agency=agencies[agency], lead=prof, featured=end is None,
                description=summary + ".\n\n세부 내용은 관리자 페이지에서 입력합니다.",
                keywords=", ".join(areas[i].title for i in area_idx),
            )
            project.areas.set(areas[i] for i in area_idx)
            project.members.set(p for p in people[1:8] if p.team == team)
            projects.append(project)

        for kind, title, authors, venue, published, domestic in PUBLICATIONS:
            Publication.objects.create(
                kind=kind, title=title, authors=authors, venue=venue, published=published, domestic=domestic,
            )

        for kind, title, day, summary, who in POSTS:
            post = Post.objects.create(kind=kind, title=title, date=day, summary=summary, body=summary)
            post.people.set(people[i] for i in who)

        self.stdout.write(self.style.SUCCESS("예시 데이터를 넣었습니다."))
