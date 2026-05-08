# DummyDataGenerator

반도체 시료 관리 시스템의 테스트용 더미 데이터를 생성하여 `data/samples.json` 및 `data/orders.json`에 저장하는 CLI 도구입니다. 기존 파일이 있으면 데이터를 추가(append)하고, 없으면 새로 생성합니다. 표준 라이브러리(`json`, `os`, `random`, `datetime`, `math`)만 사용하므로 별도 설치 없이 Python 3.10 이상 환경에서 바로 실행할 수 있습니다.

## 실행 방법

```bash
python generator.py
```

메뉴에서 `[1]` 시료 생성, `[2]` 주문 생성, `[3]` 전체 생성, `[4]` 초기화, `[0]` 종료를 선택합니다.
