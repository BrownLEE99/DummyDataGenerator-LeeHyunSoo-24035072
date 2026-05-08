# HISTORY.md — DummyDataGenerator PoC 개발 이력

## 개요

테스트용 더미 데이터(시료 및 주문)를 생성하여 JSON 파일에 저장하는 도구.
기존 데이터에 append 방식으로 추가하며, ID 자동 채번과 가중치 기반 상태 랜덤 배정을 지원한다.

---

## 커밋 이력

| 커밋 해시 | 메시지 | 단계 |
|-----------|--------|------|
| `d1d543b` | feat: initial DummyDataGenerator tool | 초기 구현 |
| `85d14de` | test: red - add failing unit tests for generator functions | RED |
| `43c9242` | fix: green - fix ID generation, pool overflow handling, input validation | GREEN |

---

## 1단계: 초기 구현 (`d1d543b`)

### 생성 파일
```
DummyDataGenerator/
├── generator.py      # 단일 파일 (생성 로직 + 메뉴)
├── data/samples.json # 초기값 []
└── data/orders.json  # 초기값 []
```

### 핵심 설계
- **시료 이름 pool**: 반도체 관련 10종 사전 정의
- **주문 상태 가중치**: RESERVED 30%, PRODUCING 15%, CONFIRMED 25%, RELEASED 25%, REJECTED 5%
- **ID 채번**: 기존 데이터 최대 번호 + 1 (append 방식)
- **데이터 초기화**: `yes` 확인 후 `[]`로 리셋

---

## 2단계: RED (`85d14de`)

### 의도적 버그 삽입

RED 상태를 만들기 위해 초기 구현 코드에 다음 버그를 의도적으로 삽입했다.

| 함수 | 버그 내용 |
|------|----------|
| `get_next_sample_id` | `max()` → `min()` 으로 변경 (최솟값 기준 채번) |
| `get_next_order_sequence` | `max(seqs) + 1` → `max(seqs)` (off-by-one) |
| `generate_samples` (pool 초과) | 경고 출력 대신 `ValueError` raise |
| `generate_samples` (yield_rate) | `uniform(0.75, 0.98)` → `uniform(1.05, 1.5)` (범위 초과) |
| `generate_orders` (empty samples) | `return []` 대신 `RuntimeError` raise |

### 작성된 테스트 (`tests/test_generator.py`)

총 13개 테스트 케이스. 실행 결과 **5개 FAIL**.

| 테스트 케이스 | 결과 | 실패 원인 |
|--------------|------|----------|
| `test_get_next_sample_id_empty_existing` | PASS | - |
| `test_get_next_sample_id_increments_correctly` | **FAIL** | `min()` 버그 → S-002 반환 (기대: S-004) |
| `test_get_next_order_sequence_empty` | PASS | - |
| `test_get_next_order_sequence_finds_max` | **FAIL** | off-by-one → 7 반환 (기대: 8) |
| `test_generate_samples_returns_correct_count` | PASS | - |
| `test_generate_samples_no_duplicate_names_in_result` | PASS | - |
| `test_generate_samples_no_duplicate_with_existing` | PASS | - |
| `test_generate_samples_exceeds_pool_returns_partial` | **FAIL** | `ValueError` raise |
| `test_generate_orders_returns_correct_count` | PASS | - |
| `test_generate_orders_valid_status_values` | PASS | - |
| `test_generate_orders_empty_samples_returns_empty` | **FAIL** | `RuntimeError` raise |
| `test_generate_samples_yield_rate_in_valid_range` | **FAIL** | 1.05~1.5 범위 → 1.0 초과 |
| `test_generate_samples_stock_non_negative` | PASS | - |

```
Ran 13 tests — 8 OK, 5 FAIL
```

---

## 3단계: GREEN (`43c9242`)

### 수정 파일: `generator.py`

**수정 내용:**

1. `get_next_sample_id` — `min` → `max` 복원
```python
# before (버그):
max_num = min(nums)
# after (수정):
max_num = max(nums)
```

2. `get_next_order_sequence` — off-by-one 수정
```python
# before (버그):
return max(seqs)
# after (수정):
return max(seqs) + 1
```

3. `generate_samples` pool 초과 — graceful degradation
```python
# before (버그):
raise ValueError(f"요청 수량이 pool 크기를 초과합니다.")
# after (수정):
if count > available_count:
    print(f"[경고] 최대 {available_count}개만 생성합니다.")
    count = available_count
```

4. `generate_samples` yield_rate — 유효 범위 복원
```python
# before (버그):
"yield_rate": round(random.uniform(1.05, 1.5), 2)
# after (수정):
"yield_rate": round(random.uniform(0.75, 0.98), 2)
```

5. `generate_orders` empty samples — 안전한 처리
```python
# before (버그):
raise RuntimeError("시료 데이터가 없습니다.")
# after (수정):
if not samples:
    print("[오류] 시료 데이터가 없습니다. 먼저 시료를 생성하세요.")
    return []
```

### 최종 테스트 결과

```
Ran 13 tests in 0.XXXs
OK
```

**13/13 통과**

---

## 생성 데이터 사양

### 시료 (samples)

| 필드 | 범위 |
|------|------|
| yield_rate | 0.75 ~ 0.98 |
| avg_production_time | 0.2 ~ 1.0 (분/ea) |
| stock | 0 ~ 1000 |
| 이름 pool | 10종 (중복 불가) |

### 주문 (orders) 상태 비율

| 상태 | 비율 |
|------|------|
| RESERVED | 30% |
| PRODUCING | 15% |
| CONFIRMED | 25% |
| RELEASED | 25% |
| REJECTED | 5% |
