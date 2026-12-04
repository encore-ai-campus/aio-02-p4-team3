# 로컬 실행 방법

## 1. 준비물

- Docker Desktop
- Git

Docker Desktop을 설치하고 실행해 둡니다.

## 2. 처음 한 번만 실행

PowerShell에서 프로젝트 폴더로 이동합니다.

```powershell
cd C:\encore\aio-02-p4-team3
Copy-Item .env.example .env
docker compose up -d
```

## 3. n8n 접속

브라우저에서 아래 주소를 엽니다.

[http://localhost:5679](http://localhost:5679)

처음 접속하면 n8n 관리자 계정을 만듭니다.

## 4. 실행 중인지 확인

```powershell
docker compose ps
```

모든 서비스의 상태가 `Up` 또는 `healthy`이면 정상입니다.

## 5. 다음부터 실행할 때

```powershell
docker compose start
```

## 6. 종료할 때

```powershell
docker compose stop
```

`stop`은 데이터를 지우지 않습니다.

## 문제가 생겼을 때

n8n 로그를 확인합니다.

```powershell
docker compose logs -f n8n
```

이 프로젝트는 다른 n8n과의 포트 충돌을 피하기 위해 `5679` 포트를 사용합니다.

## 현재 상태

현재 저장소에는 로컬 실행 틀과 문서만 있습니다. 실제 n8n 워크플로우 JSON은 아직 없습니다.

워크플로우를 만든 뒤 JSON으로 내보내 `workflows/` 폴더에 저장합니다.

## 주의

`.env` 파일은 비밀번호와 암호화 키를 포함할 수 있으므로 Git에 올리지 않습니다.

아래 명령은 n8n 워크플로우, Credential, DB 데이터를 삭제할 수 있으므로 함부로 실행하지 않습니다.

```powershell
docker compose down -v
```

워크플로우 JSON은 `workflows/` 폴더에 저장하고, Credential은 n8n 화면에서 별도로 관리합니다.
