# n8n 워크플로우

이 폴더에 n8n에서 내보낸 워크플로우 JSON과 Mock Sub-workflow를 저장합니다.

현재는 `README.md`와 `.gitkeep`만 있으며, 실제 워크플로우 JSON은 아직 없습니다.

## 추가 방법

1. n8n에서 워크플로우를 만듭니다.
2. 워크플로우 메뉴에서 `Download` 또는 `Export`를 선택합니다.
3. JSON 파일을 이 폴더에 저장합니다.
4. 팀원이 n8n 화면에서 `Import from File`로 불러옵니다.

Compose를 실행하면 이 폴더가 컨테이너의 `/files/workflows`에 읽기 전용으로 연결됩니다. n8n이 파일을 자동으로 import하지는 않습니다.

## 파일 이름 규칙

- `be1-main.json`
- `be2-agent-mock.json`
- `be3-agent-mock.json`

워크플로우 JSON에는 API key, OAuth secret, DB password를 저장하지 않습니다. Credential은 n8n 화면에서 별도로 생성합니다.
