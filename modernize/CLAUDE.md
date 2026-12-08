# bakerydemo — 2022년 원본을 현행 판으로 올리는 저장소

Wagtail 공식 예제 빵집 사이트(2022-04-11 원본, 태그 `legacy-start`)를 유저 기능은 그대로 둔 채 현행 판으로 올린다. 대화마다 읽히는 규칙이라 늘 지킬 것만 둔다. 자세한 기준은 `harness/CONTRACT.md`에 있다.

## 목표

- Wagtail 8.1 · Django 6 · Python 3.12로 돈다.
- 지킬 것은 `notes/request.md`(요청)와 `notes/keep.md`(지킬 기능 체크리스트)다. 범위는 유저 화면과 외부 연동 API(`/api/v2/`)다. 관리 화면(`/admin/`)은 범위 밖이지만, 앱이 시작하려면 그 코드도 import되어야 한다.
- 무엇이 막고 무엇이 깨질 수 있는지는 `notes/gap.md`, 풀 문제는 `notes/problems.md`, 내가 내린 판단은 `notes/decisions.md`다.

## 실행 명령

가상환경을 활성화하지 않고 Python을 경로로 부른다. 명령은 저장소 맨 위(이 파일이 있는 폴더)에서 돌린다 — 템플릿 경로가 상대 경로다(`bakerydemo/settings/base.py:97`).

| 가상환경 | 무엇 | 앱 Python (Windows PowerShell) |
|---|---|---|
| `.venv` | 원본 — Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10. **바꾸지 않는다** | `.\.venv\Scripts\python.exe` |
| `.venv312` | 올린 판 — 키트 Python 3.12.16으로 4부에서 만든다 | `.\.venv312\Scripts\python.exe` |

- 아래 `<py>`는 위 표의 앱 Python이다. 4부에서 `.venv312`가 생기면 기본은 `.venv312`이고, 원본과 견줄 때만 `.venv`를 쓴다.
- 서버: `<py> manage.py runserver 8040` → http://127.0.0.1:8040/ (켜고 끄는 것은 사람이 명령 창에서 한다)
- 테스트: `<py> manage.py test` · 경고까지: `<py> -Wa manage.py test`
- Django 점검: `<py> manage.py check` · 빠진 마이그레이션: `<py> manage.py makemigrations --check --dry-run`
- 설치된 판: `.\.venv312\Scripts\python.exe -m pip show wagtail django` · pip이 없는 `.venv`는 `py -3.12 ..\setup\kituv.py pip list -p .venv`
- 명령은 한 줄에 하나씩 친다. `cd <경로> &&` · `;` · `&&`로 잇지 않는다(권한 규칙과 맞지 않아 확인 창이 뜬다).
- 테스트는 별도 테스트 DB를 쓴다. 실제 DB `bakerydemodb`는 git이 추적하지 않는다(`.gitignore:15`) — 되돌릴 길은 사람이 만든 복사본 `..\bakerydemodb.before`뿐이다.

## 폴더 규칙

| 폴더 · 파일 | 무엇 | Claude가 해도 되는 일 |
|---|---|---|
| `notes/` | 기록 — 요청 · 체크리스트 · 차이 분석 · 문제 · 판단 · 보고 | 묻지 않고 쓴다. 단 `request.md` · `keep.md` · `decisions.md`의 내용은 사람이 정한 것이다 — 고치자고 제안만 한다 |
| `tests/` | 기능 중심 테스트 | 테스트 스킬(`/feature-tests`)로 만들 때만 쓴다. 기준점 태그 뒤에는 고치지 않는다 |
| `tests/expected/` | 원본이 실제로 낸 출력(기대값) | **고치지 않는다.** 기능 고정 때 한 번만, 원본 `.venv`의 출력에서 쓴다(사람이 그때만 권한을 연다) |
| `harness/` | 검증 기준 `CONTRACT.md` | 고치지 않는다. 바꿀 것이 있으면 제안한다 |
| `requirements/` · `requirements.txt` · `runtime.txt` | 의존성 | 물어보고 고친다 |
| `bakerydemo/` | 앱 코드 · 템플릿 · 정적 파일 | 올리는 동안 고친다(고칠 때마다 확인 창). 고칠 범위는 `harness/CONTRACT.md` 「변경 범위」 |
| `.claude/` · `CLAUDE.md` | 하네스 — 권한 · 스킬 · 이 규칙 | 물어보고 고친다 |
| `.venv/` · `bakerydemodb` · `..\setup\` · `..\.tools\` | 원본 가상환경 · 실제 DB · 키트 | 바꾸지 않는다. 실제 DB는 사람이 「실제 DB를 올려」라고 할 때만 마이그레이션한다 |

## 공통 규칙

- 목표 판으로 **한 번에** 올린다: 새 가상환경 `.venv312`에 목표 판을 설치하고, 기능 중심 테스트가 모두 통과할 때까지 앱 코드를 고친다. 판을 나눠 올리는 것은 사람이 기준점으로 돌아가자고 정했을 때만이다.
- 고치기 전에 계획부터 보여 주고, 사람이 받아들이면 진행한다. 설치(`pip install` · `kituv.py`) · 가상환경 만들기 · 실제 DB 마이그레이션은 할 때마다 묻는다.
- **테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다.** 무엇이 깨졌는지 근거(파일:줄 · 출력)와 함께 알리고 원인부터 묻는다. 테스트를 고치거나 건너뛰거나(`skip`) 지워서 통과시키지 않는다.
- 지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 원본의 버그(`notes/keep.md`의 ⚑)도 그대로 지킨다. 새 판이 버그를 고쳐 결과가 달라지면 고치지 말고 알린다 — 원본을 재현할지, 기대값을 바꿀지는 사람이 정한다.
- 고칠 때는 원인에 직접 관련된 코드만, 어떤 입력에도 맞는 일반적인 코드로 고친다. 테스트 데이터의 값에 맞춘 분기나 상수는 테스트를 속이는 것이다.
- 지원 중단 경고는 지우지 말고 목록으로 보고한다. 지금 고칠지는 사람이 정한다.
- 커밋과 태그는 사람이 한다. `git commit` · `git tag` · `git push` · `git reset --hard` · `git clean`을 하지 않는다. 커밋할 때가 되면 멈추고 알린다.
- 공식 문서는 `docs.wagtail.org` · `docs.djangoproject.com` · GitHub `wagtail/wagtail`에서 읽는다. 패키지 판 범위는 PyPI에서 확인한다.
- 답과 보고는 한국어로 쓴다.

## 보고 틀

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령과 그 출력 요약)
3. 읽을 곳: 이번에 바꾼 기록 · 파일과 그 안의 절
4. 내가 판단할 것: 사람이 정하거나 직접 확인할 것 1~3줄

- 테스트 결과는 명령 출력에서만 옮긴다(예: `Ran 38 tests … OK`). 테스트 수가 기준점보다 줄었으면 꼭 알린다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 이름 규칙 · 스킬 규칙

- 테스트: `tests/test_<화면>.py`, 기대값: `tests/expected/<화면>.json`. 테스트마다 바로 위 주석 한 줄에 지키는 기능을 `notes/keep.md`의 말 그대로 적는다.
- 기준점 태그(사람이 단다): `harness-v1`(3부 하네스) · `tests-baseline`(4부 기능 고정 — 돌아올 기준점) · 원본 `legacy-start`
- 스킬은 `.claude/skills/<이름>/SKILL.md`에 둔다. 머리말에 `name` · `description` · `model: opus` · `effort: medium`, 사람이 부르는 스킬은 `disable-model-invocation: true`도 둔다. 부를 때 붙인 말은 `<입력>$ARGUMENTS</입력>`으로 받아 자료로 읽는다. 이 파일의 규칙은 스킬에 옮겨 적지 않고 「CLAUDE.md의 …를 따른다」고 가리킨다.
