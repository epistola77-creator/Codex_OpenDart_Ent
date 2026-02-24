# OpenDART MCP Server (Docker)

시놀로지 **DS718+ (Intel Celeron)** 환경에서도 가볍게 돌릴 수 있도록 만든 OpenDART 전자공시 조회용 MCP 서버입니다.

- 런타임: Python + 공식 MCP SDK(`mcp`)
- 기본 전송: `streamable-http` (OpenAI Agent Builder 연결 용이)
- 컨테이너 베이스: `python:3.12-alpine` (경량)

---

## 1) 제공 MCP Tool

### `get_disclosure_list`
공시 목록 조회 (`list.json`)

필수 파라미터:
- `corp_code`: 법인코드(8자리)
- `bgn_de`: 시작일(YYYYMMDD)
- `end_de`: 종료일(YYYYMMDD)

### `get_company_overview`
기업 개황 조회 (`company.json`)

필수 파라미터:
- `corp_code`: 법인코드(8자리)

### `get_financial_statement`
단일회사 주요계정 조회 (`fnlttSinglAcnt.json`)

필수 파라미터:
- `corp_code`: 법인코드(8자리)
- `bsns_year`: 사업연도(YYYY)
- `reprt_code`: 보고서코드 (예: `11011` 사업보고서)

---

## 2) 로컬 개발/실행

### 사전 준비
1. OpenDART API Key 발급
2. `.env` 파일 생성

```bash
cp .env.example .env
```

`.env` 예시:

```env
DART_API_KEY=발급받은키
MCP_TRANSPORT=streamable-http
MCP_HOST=0.0.0.0
MCP_PORT=8000
DART_TIMEOUT_SECONDS=20
```

### Docker Compose 실행

```bash
docker compose up -d --build
```

로그 확인:

```bash
docker compose logs -f
```

중지:

```bash
docker compose down
```

---

## 3) OpenAI Agent Builder 연동

Agent Builder에서 MCP 서버를 원격 HTTP로 등록할 때 아래 값을 사용합니다.

- URL: `http://<서버IP>:8000/mcp`
- Transport: Streamable HTTP

예: NAS IP가 `192.168.0.10` 이면
- `http://192.168.0.10:8000/mcp`

> 보안 권장: 내부망에서 먼저 검증 후, 외부 공개 시 Reverse Proxy + HTTPS + 접근제어를 적용하세요.

---

## 4) 시놀로지 DS718+ 배포 가이드

아래 두 가지 방식 중 편한 방법으로 배포하세요.

## A. SSH + docker compose 방식 (추천)

### 1) NAS에서 SSH 활성화
- DSM → 제어판 → 터미널 및 SNMP → SSH 서비스 활성화

### 2) 프로젝트 업로드
로컬에서:

```bash
scp -r . <nas_user>@<nas_ip>:/volume1/docker/opendart-mcp
```

### 3) NAS 접속 후 실행

```bash
ssh <nas_user>@<nas_ip>
cd /volume1/docker/opendart-mcp
cp .env.example .env
vi .env   # DART_API_KEY 입력

docker compose up -d --build
```

### 4) 상태 확인

```bash
docker ps
docker compose logs -f
```

## B. DSM Container Manager(UI) 방식

1. DSM의 **Container Manager** 실행
2. 프로젝트 탭에서 `docker-compose.yml` 기반 프로젝트 생성
3. 프로젝트 경로 지정(`/volume1/docker/opendart-mcp`)
4. `.env` 파일에 `DART_API_KEY` 입력
5. 배포 실행

---

## 5) DS718+ 최적화 팁 (경량 운영)

1. 불필요한 로깅 최소화
2. Docker 이미지 정리
   ```bash
   docker image prune -f
   ```
3. 동시 요청이 매우 많다면 Reverse Proxy(Nginx) 앞단 배치 고려
4. 필요 시 CPU/메모리 제한 설정 예시:
   ```yaml
   services:
     opendart-mcp:
       deploy:
         resources:
           limits:
             cpus: '1.00'
             memory: 512M
   ```

---

## 6) 수동 API 확인 예시

```bash
curl "http://localhost:8000/mcp"
```

정상 동작 시 MCP 엔드포인트가 응답합니다. 실제 툴 호출은 Agent Builder 또는 MCP 클라이언트에서 수행합니다.

---

## 7) 파일 구성

- `server.py`: MCP 서버 및 OpenDART API 호출 로직
- `requirements.txt`: Python 의존성
- `Dockerfile`: 경량 컨테이너 이미지 정의
- `docker-compose.yml`: 실행 정의
- `.env.example`: 환경 변수 샘플

