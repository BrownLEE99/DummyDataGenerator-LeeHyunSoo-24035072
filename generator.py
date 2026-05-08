import json
import os
import random
import math
from datetime import datetime, timedelta

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
SAMPLES_FILE = os.path.join(DATA_DIR, "samples.json")
ORDERS_FILE = os.path.join(DATA_DIR, "orders.json")

SAMPLE_NAMES: list[str] = [
    "실리콘 웨이퍼-8인치",
    "GaN 에피택셀-4인치",
    "SiC 파워기판-6인치",
    "포토레지스트-PR7",
    "산화막 웨이퍼-SiO2",
    "GaAs 기판-2인치",
    "InP 웨이퍼-3인치",
    "질화규소 박막-Si3N4",
    "알루미나 기판-Al2O3",
    "SOI 웨이퍼-200mm",
]

CUSTOMERS: list[str] = [
    "삼성전자 파운드리",
    "SK하이닉스",
    "LG이노텍",
    "DB하이텍",
    "한국전자통신연구원",
    "서울대학교 반도체연구소",
    "KAIST",
    "포항공대",
]

ORDER_STATUS_POOL: list[str] = (
    ["RESERVED"] * 30
    + ["PRODUCING"] * 15
    + ["CONFIRMED"] * 25
    + ["RELEASED"] * 25
    + ["REJECTED"] * 5
)


def load_json(filepath: str) -> list[dict]:
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(filepath: str, data: list[dict]) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_next_sample_id(existing: list[dict]) -> str:
    if not existing:
        return "S-001"
    nums = []
    for s in existing:
        try:
            nums.append(int(s["sample_id"].split("-")[1]))
        except (KeyError, IndexError, ValueError):
            pass
    # BUG: uses min instead of max
    next_num = min(nums) + 1 if nums else 1
    return f"S-{next_num:03d}"


def get_next_order_sequence(existing: list[dict]) -> int:
    if not existing:
        return 1
    seqs = []
    for o in existing:
        try:
            seqs.append(int(o["order_id"].split("-")[-1]))
        except (KeyError, IndexError, ValueError):
            pass
    # BUG: returns max instead of max+1
    return max(seqs) if seqs else 1


def generate_samples(count: int, existing: list[dict]) -> list[dict]:
    used_names = {s["name"] for s in existing}
    available_names = [n for n in SAMPLE_NAMES if n not in used_names]

    if count > len(available_names):
        # BUG: raises ValueError instead of capping gracefully
        raise ValueError(f"요청 개수({count})가 사용 가능한 이름 수({len(available_names)})를 초과합니다.")

    if count == 0:
        print("  [경고] 추가할 수 있는 시료 이름이 없습니다. (10종 모두 등록됨)")
        return []

    chosen_names = random.sample(available_names, count)
    new_samples: list[dict] = []
    next_id_num = _parse_sample_num(get_next_sample_id(existing))

    now = datetime.now()
    for i, name in enumerate(chosen_names):
        sample: dict = {
            "sample_id": f"S-{(next_id_num + i):03d}",
            "name": name,
            "avg_production_time": round(random.uniform(0.2, 1.0), 4),
            # BUG: yield_rate exceeds 1.0
            "yield_rate": round(random.uniform(1.05, 1.5), 4),
            "stock": random.randint(0, 1000),
            "created_at": now.isoformat(),
        }
        new_samples.append(sample)

    return new_samples


def _parse_sample_num(sample_id: str) -> int:
    try:
        return int(sample_id.split("-")[1])
    except (IndexError, ValueError):
        return 1


def generate_orders(
    count: int,
    samples: list[dict],
    existing_orders: list[dict],
) -> list[dict]:
    if not samples:
        # BUG: raises RuntimeError instead of returning []
        raise RuntimeError("등록된 시료가 없습니다. 먼저 시료 데이터를 생성하세요.")

    next_seq = get_next_order_sequence(existing_orders)
    now = datetime.now()
    new_orders: list[dict] = []

    for i in range(count):
        created_at = now - timedelta(days=random.uniform(0, 30))
        updated_at = created_at + timedelta(
            seconds=random.uniform(0, (now - created_at).total_seconds())
        )
        date_str = created_at.strftime("%Y%m%d")
        order_id = f"ORD-{date_str}-{(next_seq + i):04d}"

        order: dict = {
            "order_id": order_id,
            "sample_id": random.choice(samples)["sample_id"],
            "customer": random.choice(CUSTOMERS),
            "quantity": random.randint(50, 500),
            "status": random.choice(ORDER_STATUS_POOL),
            "created_at": created_at.isoformat(),
            "updated_at": updated_at.isoformat(),
        }
        new_orders.append(order)

    return new_orders


def print_summary(new_samples: list[dict], new_orders: list[dict]) -> None:
    sep = "=" * 60

    if new_samples:
        print(sep)
        print(f"  시료 요약 ({len(new_samples)}개 생성)")
        print(sep)
        header = f"  {'ID':<8} {'이름':<30} {'생산시간':>8} {'수율':>6} {'재고':>6}"
        print(header)
        print("-" * 60)
        for s in new_samples:
            print(
                f"  {s['sample_id']:<8} {s['name']:<30} "
                f"{s['avg_production_time']:>8.4f} {s['yield_rate']:>6.4f} {s['stock']:>6}"
            )

    if new_orders:
        print(sep)
        print(f"  주문 요약 ({len(new_orders)}개 생성)")
        print(sep)
        header = f"  {'주문ID':<22} {'시료ID':<8} {'고객사':<22} {'수량':>5} {'상태':<12}"
        print(header)
        print("-" * 60)
        for o in new_orders:
            print(
                f"  {o['order_id']:<22} {o['sample_id']:<8} "
                f"{o['customer']:<22} {o['quantity']:>5} {o['status']:<12}"
            )

        statuses = [o["status"] for o in new_orders]
        total = len(statuses)
        print(sep)
        print("  상태별 분포:")
        for status in ["RESERVED", "PRODUCING", "CONFIRMED", "RELEASED", "REJECTED"]:
            cnt = statuses.count(status)
            pct = cnt / total * 100 if total else 0
            bar = "#" * math.ceil(pct / 5)
            print(f"    {status:<12} {cnt:>4}개  ({pct:5.1f}%)  {bar}")

    print(sep)


def main() -> None:
    sep = "=" * 60
    print(sep)
    print("  반도체 시료 관리 시스템 - DummyDataGenerator")
    print(sep)

    while True:
        print("\n  [1] 시료 더미 데이터 생성")
        print("  [2] 주문 더미 데이터 생성")
        print("  [3] 전체 생성 (시료 + 주문)")
        print("  [4] 데이터 초기화")
        print("  [0] 종료")
        choice = input("\n  선택 > ").strip()

        if choice == "0":
            print("\n  종료합니다.")
            break

        elif choice == "1":
            try:
                n = int(input("  생성할 시료 개수 > ").strip())
                if n <= 0:
                    raise ValueError
            except ValueError:
                print("  [오류] 유효한 양의 정수를 입력하세요.")
                continue

            existing = load_json(SAMPLES_FILE)
            new_samples = generate_samples(n, existing)
            if new_samples:
                save_json(SAMPLES_FILE, existing + new_samples)
                print(f"\n[완료] 시료 {len(new_samples)}개가 data/samples.json에 추가되었습니다.")
                print_summary(new_samples, [])

        elif choice == "2":
            try:
                m = int(input("  생성할 주문 개수 > ").strip())
                if m <= 0:
                    raise ValueError
            except ValueError:
                print("  [오류] 유효한 양의 정수를 입력하세요.")
                continue

            all_samples = load_json(SAMPLES_FILE)
            existing_orders = load_json(ORDERS_FILE)
            new_orders = generate_orders(m, all_samples, existing_orders)
            if new_orders:
                save_json(ORDERS_FILE, existing_orders + new_orders)
                print(f"\n[완료] 주문 {len(new_orders)}개가 data/orders.json에 추가되었습니다.")
                print_summary([], new_orders)

        elif choice == "3":
            try:
                n = int(input("  생성할 시료 개수 > ").strip())
                m = int(input("  생성할 주문 개수 > ").strip())
                if n <= 0 or m <= 0:
                    raise ValueError
            except ValueError:
                print("  [오류] 유효한 양의 정수를 입력하세요.")
                continue

            existing_samples = load_json(SAMPLES_FILE)
            new_samples = generate_samples(n, existing_samples)
            all_samples = existing_samples + new_samples
            if new_samples:
                save_json(SAMPLES_FILE, all_samples)
                print(f"\n[완료] 시료 {len(new_samples)}개가 data/samples.json에 추가되었습니다.")

            existing_orders = load_json(ORDERS_FILE)
            new_orders = generate_orders(m, all_samples, existing_orders)
            if new_orders:
                save_json(ORDERS_FILE, existing_orders + new_orders)
                print(f"[완료] 주문 {len(new_orders)}개가 data/orders.json에 추가되었습니다.")

            if new_samples or new_orders:
                print_summary(new_samples, new_orders)

        elif choice == "4":
            confirm = input("  정말 초기화하시겠습니까? (yes/no) > ").strip().lower()
            if confirm == "yes":
                save_json(SAMPLES_FILE, [])
                save_json(ORDERS_FILE, [])
                print("\n[완료] samples.json, orders.json이 초기화되었습니다.")
            else:
                print("  초기화를 취소했습니다.")

        else:
            print("  [오류] 유효한 메뉴 번호를 입력하세요.")


if __name__ == "__main__":
    main()
