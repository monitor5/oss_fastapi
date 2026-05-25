# FastAPI Course Records API

FastAPI로 만든 수강기록 관리 API입니다. 수강기록은 `courses.json` 파일에 저장됩니다.

## 실행

```bash
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API

- `GET /`: 서버 실행 확인
- `GET /courses`: 전체 수강기록 조회
- `GET /courses/{course_index}`: 특정 수강기록 조회
- `GET /courses/storage`: 저장 중인 JSON 파일 경로 확인
- `POST /courses`: 수강기록 추가

## POST 예시

```json
{
  "course_name": "인간로봇상호작용",
  "year": "2026",
  "semester": "2",
  "grade": "A+"
}
```
