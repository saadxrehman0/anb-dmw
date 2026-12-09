"""Fixed keyword rules for item types. First matching rule wins, in the order listed.
Anything no rule matches stays untagged (type NULL) and goes on Saad's labelling list.
"""
import re

TASI_RULES = [
    ('up', r'^TASI\s+(?:rose|increased|gained|climbed|advanced|edged up|added|jumped|surged|rebounded|ended .*higher|closed .*higher)'),
    ('down', r'^TASI\s+(?:fell|declined|decreased|dropped|slipped|edged down|lost|retreated|slid|tumbled|ended .*lower|closed .*lower)'),
    ('flat', r'^TASI\s+(?:was unchanged|closed flat|ended flat|remained flat|closed unchanged)'),
]

GLOBAL_RULES = [
    ('us_mixed', r'^(?:(?:U\.S\.|US) (?:stocks?|equities|stock indexes|indexes)|Wall Street) [^.]*\bmixed\b'),
    ('us_up', r'^(?:(?:U\.S\.|US) (?:stocks?|equities|stock indexes|indexes)|Wall Street) [^.]*\b(?:rose|gained|higher|climbed|advanced|rallied|up|record|rebounded|jumped)\b'),
    ('us_down', r'^(?:(?:U\.S\.|US) (?:stocks?|equities|stock indexes|indexes)|Wall Street) [^.]*\b(?:fell|declined|lower|dropped|slipped|down|retreated|slid|slide|selloff|tumbled)\b'),
    ('asia_only', r'^Asian (?:stocks?|equities|markets|shares?|share markets|stock markets)'),
]

ECONOMIC_RULES = [
    ('foreign_ownership', r'foreign ownership|foreign investors?\b|non-institutional foreign|QFI'),
    ('inflation', r'\binflation\b|\bCPI\b|consumer price|wholesale price|\bWPI\b'),
    ('pmi', r'\bPMI\b|purchasing managers'),
    ('gdp', r'\bGDP\b|gross domestic product|economic growth|non-oil activit'),
    ('banking', r'\bSAMA\b|central bank|\bbanks?\b|deposits|money supply|\bloans?\b|lending|point[- ]of[- ]sale|\bPOS\b|mortgage'),
    ('oil_energy', r'\boil\b|\bOPEC\b|crude|\bBrent\b|\bLNG\b|natural gas|barrels'),
    ('fiscal', r'budget|deficit|surplus|government revenue|public debt|sukuk|bond issuance|\bNDMC\b|Ministry of Finance'),
    ('trade', r'\bexports?\b|\bimports?\b|trade balance|certificates of origin|non-oil exports'),
    ('real_estate', r'real estate|housing|construction|\brents?\b|property'),
    ('tourism', r'touris|visitors|hotel|pilgrims?|Umrah|Hajj'),
    ('labor', r'unemployment|labou?r market|employment|workforce|jobs\b'),
    ('capital_market', r'\bCMA\b|Tadawul|Saudi Exchange|market capitali[sz]ation|\bIPO'),
    ('industry_mining', r'industr|mining|factor(?:y|ies)|manufactur'),
    ('investment', r'\bFDI\b|foreign direct investment|\binvestments?\b'),
    ('regulation', r'\blaw\b|regulations?\b|Official Gazette|anti-dumping|duties|\bAuthority\b'),
]

CORPORATE_RULES = [
    ('dividend', r'dividend'),
    ('market_flows', r'foreign institutions|foreign investors|net (?:buyers|sellers)|foreign ownership'),
    ('mou', r'\bMoU\b|memorandum of understanding|non-binding'),
    ('ipo_listing', r'\bIPO\b|initial public offering|listing on|to list|direct listing|offering price|book-?building|subscription'),
    ('capital_change', r'capital increase|increase (?:its|the) capital|rights issue|bonus shares|capital reduction|reduce (?:its|the) capital|buy ?back|treasury shares'),
    ('m_and_a', r'acqui|merger|\bmerge\b|stake in|sale of (?:its|a|the)|divest'),
    ('financing', r'facilit(?:y|ies)|financing|\bloan\b|sukuk|\bbonds?\b|credit line|refinanc'),
    ('contract', r'contract|awarded|\baward\b|letter of award|tender|project valued|signed an? (?:\w+ ){0,3}agreement'),
    ('financial_impact', r'financial impact|expected impact|impact on'),
    ('results', r'net (?:profit|loss|income)|results|earnings|revenue'),
    ('board_mgmt', r'\bboard\b|\bCEO\b|chairman|appoint|resign|general assembly|\bEGM\b|\bAGM\b'),
    ('license_approval', r'licen[cs]e|approval|approved|permit|accreditation|certificate'),
    ('expansion', r'\bopen(?:ed|ing|s)?\b|new (?:branch|branches|showroom|stations?|store)|launch'),
    ('pif_sovereign', r'Public Investment Fund|\bPIF\b'),
]

EVENT_RULES = [
    ('dividend', r'dividend'),
    ('general_assembly', r'general assembly|\bEGM\b|\bOGM\b|\bAGM\b'),
    ('ipo_subscription', r'\bIPO\b|subscription|book-?building|listing|offering'),
    ('capital_change', r'capital|rights|bonus|split'),
    ('results', r'results|earnings|earning call'),
    ('board_meeting', r'board meeting'),
    ('conference', r'conference'),
]

ECOCAL_RULES = [
    ('us', r'^(?:US|U\.S\.)\b'),
    ('ksa', r'^(?:KSA|Saudi)\b'),
    ('china', r'^China\b'),
    ('eurozone', r'^(?:Eurozone|EU|Euro|Germany|France|UK)\b'),
    ('japan', r'^Japan\b'),
    ('oil', r'crude|oil|OPEC|EIA|API'),
]

RULESETS = {
    'TASI': TASI_RULES, 'Global': GLOBAL_RULES, 'Economic': ECONOMIC_RULES,
    'Corporate': CORPORATE_RULES, 'Event calendar': EVENT_RULES, 'Economic calendar': ECOCAL_RULES,
}


def tag(section, text_en, extra=None):
    """Return (type, rule_pattern) or (None, None)."""
    if section == 'Results':
        return (extra, 'results: sign of YoY change; negative current profit = loss') if extra else (None, None)
    for name, pat in RULESETS.get(section, []):
        flags = 0 if section in ('TASI', 'Global', 'Economic calendar') else re.I
        if re.search(pat, text_en or '', flags):
            return name, pat
    return None, None
