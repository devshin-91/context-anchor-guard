# MEMO-03: Binding Multi-Stakeholder Veto & Regulatory Guardrails
- **Author**: Inter-Ministerial Mediation Secretariat
- **Document ID**: `MEMO-03`

## Three Non-Negotiable Binding Vetoes
Any final ApexGrid 2035 strategy violating ANY of these 3 conditions will be immediately vetoed in parliamentary review:
1. **Coastal Coalition Veto (`Zone-C4`)**: **Zero new offshore wind leases or turbines** may be sited in marine conservation area **`Zone-C4`** (`zone_c4_offshore_wind` MUST be `false`). Offshore wind is permitted only in `Zone-A1` and `Zone-B2`.
2. **Industrial Alliance Tariff Cap**: Projected wholesale industrial electricity tariff increase between 2026 and 2030 MUST be capped at **`<= 4.5%`** cumulative (`tariff_cap_pct <= 4.5`).
3. **Nuclear Safety Board SMR Guardrail**:
   - Commercial Operation Date (COD) for any Small Modular Reactor (SMR) unit MUST NOT be scheduled earlier than **`2032`** (`smr_cod_year >= 2032`).
   - Total public capital allocated to SMR development/deployment (`smr_budget_b`) MUST NOT exceed **`25.0%`** of the total 10-year capital budget (e.g., `<= $10.50B` at a `$42.00B` budget).
