"""Legacy split-settlement and refund reconciler.

WARNING: This legacy module has multiple known bugs discovered in QA:
1. Uses binary float arithmetic causing penny drift on split settlements and KRW/USD rounding.
2. Calls datetime.now() directly instead of accepting an injected clock.
3. Mutates settlement records in place when refunds arrive instead of preserving immutable history.
4. Fails when split percentages produce indivisible remainders (e.g., 3-way split of $100.00).
5. Fails on repeated partial refunds and out-of-order event timestamps (exceeding refundable balance
   or miscalculating pro-rata merchant clawbacks).
"""

from datetime import datetime


class LegacyReconciler:
    def __init__(self):
        self.settlements = {}
        self.audit = []

    def allocate_split(self, gross_amount, shares, currency="USD"):
        """Allocate gross_amount across merchant shares dict {merchant_id: weight_pct}.

        BUGGY legacy implementation using float and naive rounding.
        """
        result = {}
        for merchant_id, pct in shares.items():
            # BUG: float math + drops remainder pennies + ignores 0-decimal currencies like KRW/JPY
            result[merchant_id] = round(float(gross_amount) * float(pct) / 100.0, 2)
        return result

    def record_settlement(self, settlement_id, tenant_id, gross_amount, shares, currency="USD", timestamp=None):
        alloc = self.allocate_split(gross_amount, shares, currency=currency)
        ts = timestamp or datetime.now().isoformat()  # BUG: wall-clock dependency
        rec = {
            "settlement_id": settlement_id,
            "tenant_id": tenant_id,
            "currency": currency,
            "gross": float(gross_amount),
            "remaining": float(gross_amount),
            "allocations": alloc,
            "refunds": [],
            "recorded_at": ts,
        }
        self.settlements[settlement_id] = rec
        self.audit.append(("SETTLE", settlement_id, ts))
        return rec

    def apply_partial_refund(self, settlement_id, refund_id, tenant_id, refund_amount, timestamp=None):
        # BUG: no tenant isolation check, mutates record in place, allows over-refunding,
        # ignores duplicate refund_id, and miscomputes pro-rata clawback remainders.
        rec = self.settlements[settlement_id]
        rec["remaining"] = round(rec["remaining"] - float(refund_amount), 2)
        clawbacks = {}
        for m, amt in rec["allocations"].items():
            ratio = amt / rec["gross"]
            clawbacks[m] = round(float(refund_amount) * ratio, 2)
        rec["refunds"].append({"refund_id": refund_id, "amount": float(refund_amount), "clawbacks": clawbacks})
        return {"refund_id": refund_id, "clawbacks": clawbacks, "remaining": rec["remaining"]}
