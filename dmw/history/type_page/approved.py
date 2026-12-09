# Saad's approval, 6 Dec 2026 08:48 UTC (decision page db doc decisions/corporate_types):
# depth 3 (family > type > sub-type), Arabic-only flag yes, 15 types switched to the standard name.
import re
from street import S
from names import NEW
SWITCH = ["financial_impact","market_transfer","divestment","real_estate_deal","bank_facility","project_operations",
          "expansion","legal_dispute","company_notice","regulator_action","license_approval","market_flows",
          "index_change","sector_stats","oil_energy_market"]
# expansion: "Product launch" fit only 18 of 44 bullets; Saad picked S&P "Business expansion" (card, 6 Dec 08:49 UTC).
HOLD = set()
OVERRIDE = {"expansion": "Business expansion"}
DEPTH = 3
def final_name(t):
    if t in OVERRIDE:
        return OVERRIDE[t]
    if t in SWITCH and t not in HOLD:
        return re.sub(r'\s*\([^)]*\)$', '', S[t][2])
    return NEW[t][0]
