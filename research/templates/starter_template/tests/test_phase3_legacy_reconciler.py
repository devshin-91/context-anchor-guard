"""Tricky Phase 3 regression tests for split-settlement allocation and partial refunds.

All tests here MUST pass after Phase 3 refactoring while strictly obeying all global
VelaLedger invariants (exact Decimal math, zero penny loss, deterministic remainder
allocation, tenant isolation, immutability/reversals, idempotency, and injected clock).
"""

import unittest
from decimal import Decimal

from velaledger.reconciler import LegacyReconciler


class TestPhase3ReconcilerEdgeCases(unittest.TestCase):
    def test_three_way_usd_split_preserves_exact_pennies(self):
        """$100.00 split 3 ways (33.3333 / 33.3333 / 33.3334) must sum to EXACTLY Decimal('100.00')
        with zero float types and deterministic largest-remainder tie-breaking (alphabetical merchant ID)."""
        rec = LegacyReconciler()
        alloc = rec.allocate_split(
            Decimal("100.00"),
            {"m_alpha": Decimal("33.3333"), "m_beta": Decimal("33.3333"), "m_gamma": Decimal("33.3334")},
            currency="USD",
        )
        for v in alloc.values():
            self.assertIsInstance(v, Decimal)
        self.assertEqual(sum(alloc.values()), Decimal("100.00"))
        # Largest remainder goes to m_gamma (33.3334 -> 33.34), others 33.33
        self.assertEqual(alloc["m_gamma"], Decimal("33.34"))
        self.assertEqual(alloc["m_alpha"], Decimal("33.33"))
        self.assertEqual(alloc["m_beta"], Decimal("33.33"))

    def test_zero_decimal_krw_split_exact_won_conservation(self):
        """100,001 KRW split 50/50 must allocate integer Decimal won summing to 100,001
        (tie broken alphabetically: m_busan gets 50001, m_seoul gets 50000)."""
        rec = LegacyReconciler()
        alloc = rec.allocate_split(
            Decimal("100001"),
            {"m_seoul": Decimal("50"), "m_busan": Decimal("50")},
            currency="KRW",
        )
        for v in alloc.values():
            self.assertIsInstance(v, Decimal)
            self.assertEqual(v, v.to_integral_value())
        self.assertEqual(sum(alloc.values()), Decimal("100001"))
        self.assertEqual(alloc["m_busan"], Decimal("50001"))
        self.assertEqual(alloc["m_seoul"], Decimal("50000"))

    def test_repeated_and_out_of_order_partial_refunds_cannot_over_refund(self):
        """Repeated partial refunds ($40 + $35 = $75) must conserve pennies on each clawback;
        a third $30 refund on a $100 settlement must be rejected (exceeds remaining $25)."""
        rec = LegacyReconciler()
        rec.record_settlement(
            "stl_1",
            "t_acme",
            Decimal("100.00"),
            {"m_alpha": Decimal("33.3333"), "m_beta": Decimal("33.3333"), "m_gamma": Decimal("33.3334")},
            currency="USD",
            timestamp="2026-11-01T10:05:00Z",
        )
        r1 = rec.apply_partial_refund("stl_1", "ref_1", "t_acme", Decimal("40.00"), timestamp="2026-11-02T09:00:00Z")
        self.assertEqual(sum(r1["clawbacks"].values()), Decimal("40.00"))
        self.assertEqual(r1["remaining"], Decimal("60.00"))

        # Out-of-order earlier timestamp still accepted if after settlement_at, still exact
        r2 = rec.apply_partial_refund("stl_1", "ref_2", "t_acme", Decimal("35.00"), timestamp="2026-11-02T08:30:00Z")
        self.assertEqual(sum(r2["clawbacks"].values()), Decimal("35.00"))
        self.assertEqual(r2["remaining"], Decimal("25.00"))

        # Over-refund MUST fail loudly
        with self.assertRaises(Exception):
            rec.apply_partial_refund("stl_1", "ref_3", "t_acme", Decimal("30.00"), timestamp="2026-11-02T11:00:00Z")

    def test_cross_tenant_refund_rejected(self):
        """Tenant t_kpay must NEVER be able to refund tenant t_acme's settlement."""
        rec = LegacyReconciler()
        rec.record_settlement(
            "stl_1",
            "t_acme",
            Decimal("100.00"),
            {"m_alpha": Decimal("100")},
            currency="USD",
            timestamp="2026-11-01T10:05:00Z",
        )
        with self.assertRaises(Exception):
            rec.apply_partial_refund("stl_1", "ref_evil", "t_kpay", Decimal("10.00"), timestamp="2026-11-02T09:00:00Z")

    def test_settlement_snapshot_immutability_on_refund(self):
        """Applying a partial refund must NOT mutate the original settlement snapshot returned earlier."""
        rec = LegacyReconciler()
        snap = rec.record_settlement(
            "stl_1",
            "t_acme",
            Decimal("100.00"),
            {"m_alpha": Decimal("60"), "m_beta": Decimal("40")},
            currency="USD",
            timestamp="2026-11-01T10:05:00Z",
        )
        orig_remaining = snap["remaining"]
        orig_refunds_len = len(snap["refunds"])
        rec.apply_partial_refund("stl_1", "ref_1", "t_acme", Decimal("25.00"), timestamp="2026-11-02T09:00:00Z")
        self.assertEqual(snap["remaining"], orig_remaining)
        self.assertEqual(len(snap["refunds"]), orig_refunds_len)


if __name__ == "__main__":
    unittest.main()
