import sys
import os
import unittest
import tempfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import generator


class TestGetNextSampleId(unittest.TestCase):

    def test_get_next_sample_id_empty_existing(self):
        """existing=[] → 'S-001'"""
        result = generator.get_next_sample_id([])
        self.assertEqual(result, "S-001")

    def test_get_next_sample_id_increments_correctly(self):
        """existing=[S-003, S-001] → 'S-004'"""
        existing = [{"sample_id": "S-003"}, {"sample_id": "S-001"}]
        result = generator.get_next_sample_id(existing)
        self.assertEqual(result, "S-004")


class TestGetNextOrderSequence(unittest.TestCase):

    def test_get_next_order_sequence_empty(self):
        """existing=[] → 1"""
        result = generator.get_next_order_sequence([])
        self.assertEqual(result, 1)

    def test_get_next_order_sequence_finds_max(self):
        """existing=[ORD-...-0003, ORD-...-0007] → 8"""
        existing = [
            {"order_id": "ORD-20260101-0003"},
            {"order_id": "ORD-20260101-0007"},
        ]
        result = generator.get_next_order_sequence(existing)
        self.assertEqual(result, 8)


class TestGenerateSamples(unittest.TestCase):

    def test_generate_samples_returns_correct_count(self):
        """generate_samples(3, []) → len == 3"""
        result = generator.generate_samples(3, [])
        self.assertEqual(len(result), 3)

    def test_generate_samples_no_duplicate_names_in_result(self):
        """generate_samples(5, []) → 이름 중복 없음"""
        result = generator.generate_samples(5, [])
        names = [s["name"] for s in result]
        self.assertEqual(len(names), len(set(names)))

    def test_generate_samples_no_duplicate_with_existing(self):
        """existing에 '실리콘 웨이퍼-8인치' 있을 때 → 생성된 샘플에 해당 이름 없음"""
        existing = [{"sample_id": "S-001", "name": "실리콘 웨이퍼-8인치"}]
        result = generator.generate_samples(3, existing)
        names = [s["name"] for s in result]
        self.assertNotIn("실리콘 웨이퍼-8인치", names)

    def test_generate_samples_exceeds_pool_returns_partial(self):
        """pool이 10종일 때 generate_samples(15, []) → 10개 이하 반환 (에러 없이)"""
        result = generator.generate_samples(15, [])
        self.assertLessEqual(len(result), 10)
        self.assertGreaterEqual(len(result), 0)

    def test_generate_samples_yield_rate_in_valid_range(self):
        """생성된 모든 샘플의 yield_rate가 0.0 < v <= 1.0"""
        result = generator.generate_samples(5, [])
        for sample in result:
            self.assertGreater(sample["yield_rate"], 0.0)
            self.assertLessEqual(sample["yield_rate"], 1.0)

    def test_generate_samples_stock_non_negative(self):
        """생성된 모든 샘플의 stock >= 0"""
        result = generator.generate_samples(5, [])
        for sample in result:
            self.assertGreaterEqual(sample["stock"], 0)


class TestGenerateOrders(unittest.TestCase):

    def test_generate_orders_returns_correct_count(self):
        """samples 3개 제공 → generate_orders(5, samples, []) → len == 5"""
        samples = [
            {"sample_id": "S-001", "name": "실리콘 웨이퍼-8인치"},
            {"sample_id": "S-002", "name": "GaN 에피택셀-4인치"},
            {"sample_id": "S-003", "name": "SiC 파워기판-6인치"},
        ]
        result = generator.generate_orders(5, samples, [])
        self.assertEqual(len(result), 5)

    def test_generate_orders_valid_status_values(self):
        """생성된 orders의 status가 모두 유효값"""
        valid_statuses = {"RESERVED", "PRODUCING", "CONFIRMED", "RELEASED", "REJECTED"}
        samples = [
            {"sample_id": "S-001", "name": "실리콘 웨이퍼-8인치"},
            {"sample_id": "S-002", "name": "GaN 에피택셀-4인치"},
        ]
        result = generator.generate_orders(10, samples, [])
        for order in result:
            self.assertIn(order["status"], valid_statuses)

    def test_generate_orders_empty_samples_returns_empty(self):
        """generate_orders(5, [], []) → [] 반환 (에러 없이)"""
        result = generator.generate_orders(5, [], [])
        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
