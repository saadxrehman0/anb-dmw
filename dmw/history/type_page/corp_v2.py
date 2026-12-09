import re
# (type, plain name, group, plain rule, regex). Checked in order on the FIRST SENTENCE; first match wins.
# If nothing matches the first sentence, the same list is tried on the whole bullet.
R=[
 ('market_flows','Investor flows and ownership','Market',
  'Foreign, retail or institutional investors as net buyers or sellers, or foreign ownership levels.',
  r'net (?:buyers?|sellers?)|foreign (?:institutions?|investors?)|ownership in (?:TASI|Tadawul)|foreign ownership'),
 ('index_change','Index changes','Market','MSCI, FTSE, S&P or other index provider adds, removes or reviews stocks.',
  r'\bMSCI\b|\bFTSE\b|S&P Dow Jones|index provider|periodic review'),
 ('sector_stats','Sector statistics','Market','Totals for a whole sector: banks\' profits or loans, cement sales, occupancy, surveys.',
  r'^(?:Saudi )?banks|^Banks operating|^Loans|cement companies|\d+ cement|occupancy|\bsurvey\b|^Competition in|^Pending applications|^Assets of (?:public )?investment funds|Real Estate Development Fund \(REDF\) deposited'),
 ('credit_rating','Credit rating','Finance','A rating agency (Fitch, Moody\'s, S&P, Tassnief and so on) rates, affirms, upgrades or downgrades.',
  r'\bFitch\b|Moody|S&P Global Ratings|Tassnief|SIMAH Rating|credit rating|rating agency|\brating\b.*\b(?:affirm|upgrad|downgrad|outlook)'),
 ('dividend','Dividend','Shareholder','Mentions a dividend.',r'dividend'),
 ('market_transfer','Move from Nomu to Main Market','Shareholder','A company moves, or applies to move, from the Parallel Market (Nomu) to the Main Market.',
  r'(?:transfer|transition|mov)\w*.{0,80}Main Market'),
 ('ipo_listing','IPO or listing','Shareholder','IPO, offering price, book-building, subscription, or the start of listing and trading.',
  r'\bIPO\b|initial public offering|offering price|book-?building|subscription|listing and trading|commence trading|direct listing|\bto list\b|listing on'),
 ('capital_change','Capital change','Shareholder','Capital increase or reduction, rights issue, bonus shares, buyback or treasury shares.',
  r'capital increase|increas\w* (?:its |the )?(?:share )?capital|rights issue|bonus shares|capital reduction|reduc\w* (?:its |the )?capital|buy ?-?back|treasury shares'),
 ('termination','Termination or cancellation','Deals','A contract, MoU, deal, project or program is cancelled, terminated, withdrawn or expires.',
  r'cancel|terminat|expiry of|expired|withdr|not to proceed'),
 ('mou','MoU or letter of intent','Deals','MoU or MoUs, memorandum, non-binding agreement or letter of intent.',
  r'\bMoUs?\b|memorand|non-binding|letter of intent|\bLoI\b'),
 ('jv_partnership','Joint venture or partnership','Deals','Joint venture, strategic partnership, cooperation or collaboration agreement.',
  r'joint venture|\bJV\b|partnership|partnered|cooperation agreement|collaboration|strategic agreement|shareholders.? agreement'),
 ('real_estate_deal','Land and property deal','Deals','Buys, sells or leases land or a property, or a lease agreement.',
  r'\bplot\b|\bland\b|\blease\b|\bsqm\b|real estate (?:units|asset)|\bauction\b'),
 ('divestment','Sale of a business or asset','Deals','The company sells or divests a business, subsidiary, stake or asset (not land).',
  r'\bdivest|completed the exit|\bexit from|\bsold (?:its|the|a|all)\b(?!.*\bplot\b)|\bsale of (?:its|the|a|all)\b(?!.*\bplot\b)|\bto sell (?:its|the|a|all)\b(?!.*\bplot\b)|completed the sale'),
 ('acquisition','Acquisition or stake purchase','Deals','The company buys a company, business or stake, or a merger.',
  r'acqui(?:re|red|ring|sition)|merger|\bmerge\b|share purchase agreement|asset purchase agreement|stake in|economic concentration'),
 ('bank_facility','Bank facility or loan','Finance','Credit facilities, financing agreement, Murabaha, loan, or renewing or rescheduling them.',
  r'credit facilit|bank facilit|facilit(?:y|ies) agreement|financing agreement|financing facilit|Murabaha|\bloans?\b(?! portfolio)|refinanc|reschedul|banking facilit|compliant facilit|Tawarruq|\bfinancing\b|working capital'),
 ('debt_issue','Sukuk or bond issue','Finance','Issues or plans sukuk or bonds, or securitization.',r'\bsukuk\b|\bbonds?\b|securiti[sz]ation|debt instruments'),
 ('contract_award','Contract award or order','Contracts','Wins or receives an award, award letter, purchase order or work order.',
  r'\bawarded\b|\baward of\b|project award|award letter|letter of award|received an? (?:\w+ )?(?:award|purchase order|work order|order)|\bwon\b|purchase order|work order|\bwins?\b'),
 ('contract_signed','Contract signed','Contracts','Signs, renews or completes a contract or service, supply, offtake or purchase agreement.',
  r'contract (?:sign|with|worth|valued)|sign\w* (?:an? |the )?(?:\S+ ){0,5}(?:contract|agreement)|contract sign|offtake|power purchase|water purchase|supply agreement|services agreement|renew\w* (?:its |the |a )?(?:\S+ ){0,3}(?:contract|agreement)'),
 ('general_assembly','General assembly','Governance','A general assembly (OGM, EGM or AGM) is called, held, or shareholders vote on something.',
  r'general assembly|\bEGM\b|\bOGM\b|\bAGM\b|shareholders approved'),
 ('board_mgmt','Board and management','Governance','Board decisions, CEO, chairman, appointments, resignations, general assemblies.',
  r'\bboard\b|\bBoD\b|\bCEO\b|chairman|appoint|resign|general assembly|\bEGM\b|\bAGM\b|managing director'),
 ('legal_dispute','Lawsuit or dispute','Regulatory','A lawsuit, court ruling, arbitration, claim or dispute.',r'lawsuit|\bcourt\b|arbitration|\bruling\b|\bverdict\b|\bdispute\b|\blitigation\b'),
 ('tax_tariff_impact','Tax or tariff impact','Regulatory','Impact of the minimum tax (DMTT), zakat, or utility tariff changes on the company.',
  r'\bDMTT\b|Minimum Top-up Tax|minimum tax|\bzakat\b|tariff'),
 ('regulator_action','Regulator action','Regulatory','A regulator (CMA, Insurance Authority, SFDA, SAMA, Competition Authority and so on) decides, suspends, fines, directs or consults.',
  r'(?:Capital Market Authority|\bCMA\b|Insurance Authority|\bIA\b|\bSFDA\b|\bSAMA\b|Central Bank|General Authority|Ministry|Authority)\b.*\b(?:suspend|fine|fined|direct|urged|required|invited|issued|approved|decid|decision|review|launched|announced)'),
 ('license_approval','License or approval','Regulatory','The company receives a license, approval, permit, accreditation or certificate.',
  r'licen[cs]e|approval|\bapproved\b|\bpermit\b|accreditation|certificate|non-objection'),
 ('oil_energy_market','Oil prices, supply and pipelines','Market','Crude oil selling prices, oil supply, exports, pipelines or energy market news.',
  r'official selling price|\bOSP|\bcrude\b|\boil\b|pipeline|barrels|\bbpd\b|Hormuz|\bLNG\b|gas prices'),
 ('accumulated_losses','Accumulated losses','Performance','Accumulated losses reach or fall below a CMA threshold (20%, 35% or 50% of capital).',
  r'accumulated loss'),
 ('emergency_event','Emergency event','Operations','A fire, accident, incident or other emergency affects the company.',
  r'\bfire\b|\baccident\b|\bincident\b|emergency'),
 ('results','Results, guidance and performance','Performance','Net profit or loss, revenue, earnings, results, debt levels or operating figures.',
  r'net (?:profit|loss|income)|fair value|revaluation|\bresults\b|earnings|revenue|\bdebt\b|backlog|capacity|\bsales\b'),
 ('financial_impact','Other financial impact','Performance','The company states a financial impact or expected impact not covered above.',
  r'financial impact|expected impact|impact on'),
 ('expansion','New branch, product or launch','Operations','Opens a branch, store or showroom, launches a product, brand or service, or sets up a subsidiary.',
  r'\bopen(?:ed|ing|s)?\b|new (?:branch|branches|showroom|stations?|store)|launch|establish\w*|incorporat|subsidiary|brand|price of|raising the price|\bname\b'),
 ('project_operations','Projects, plants and operations','Operations','Starts, builds, completes, expands, resumes or cancels a project, plant, factory or operations.',
  r'\bproject\b|\bplant\b|factory|\bfactories\b|construction|commercial operations|trial operation|production line|resum\w* operations|operations|operating|flights|expansion|commence'),
 ('pif_sovereign','PIF','Governance','The Public Investment Fund or a PIF company is the main actor.',r'Public Investment Fund\b|\bPIF\b'),
 ('company_notice','Other company notice','Governance','Other formal company notices: Sharia reviews, exclusivity periods, reservations, statements.',
  r'Sharia|Shariah|exclusivity|reservation|announced|said|stated|expects|plans'),
]
ABBR=r'(?<!\bCo)(?<!\bLtd)(?<!\bInc)(?<!\bCorp)(?<!\bSt)(?<!\bDr)(?<!\bMr)(?<!\bNo)(?<!\bJan)(?<!\bFeb)(?<!\bAug)(?<!\bSept)(?<!\bSep)(?<!\bOct)(?<!\bNov)(?<!\bDec)(?<!\bU\.S)(?<!\bB\.V)'
def first_sentence(t):
    m=re.search(r'^(.*?[a-z0-9\)])'+ABBR+r'\.\s+(?=[A-Z])',t or '')
    return m.group(1) if m else (t or '')
def tag(text):
    if not text: return None
    fs=first_sentence(text)
    for scope in (fs,text):
        for t,_,_,_,p in R:
            if re.search(p,scope,re.I if t not in('regulator_action','pif_sovereign') else 0): return t
    return None
def all_matches(text):
    fs=first_sentence(text or '')
    return [t for t,_,_,_,p in R if re.search(p,fs,re.I if t not in('regulator_action','pif_sovereign') else 0)]

STD={
 'market_flows':('IPTC','market and exchange (medtop:20000385)'),'index_change':('IPTC','market and exchange (medtop:20000385)'),
 'sector_stats':('IPTC','market trend (medtop:20000284)'),'credit_rating':('IPTC','credit rating (medtop:20000176)'),
 'dividend':('CMA','Cash Dividends'),'market_transfer':('CMA','Transfer from Parallel Market to Main Market'),
 'ipo_listing':('IPTC','stocks and securities (medtop:20000396)'),'capital_change':('CMA','Capital Alteration; Share Buy-Back and Sale'),
 'mou':('CMA','Memoranda of Understanding'),'termination':('SEC 8-K','Item 1.02 Termination of a Material Definitive Agreement'),'jv_partnership':('IPTC','joint venture (medtop:20000200)'),
 'real_estate_deal':('CMA','Sale, Purchase, Mortgage or Leasing of Assets'),'divestment':('CMA','Sale, Purchase, Mortgage or Leasing of Assets'),
 'acquisition':('IPTC','merger or acquisition (medtop:20000204)'),'bank_facility':('CMA','Obtaining Financing'),'debt_issue':('CMA','Debt Instruments'),
 'contract_award':('CMA','Contracts'),'contract_signed':('CMA','Contracts'),'general_assembly':('CMA','General Assemblies'),
 'board_mgmt':('CMA','Administrative Changes'),'legal_dispute':('CMA','Lawsuits'),'tax_tariff_impact':('Ours','no standard heading'),
 'regulator_action':('Ours','no standard heading'),'license_approval':('CMA','SAMA Approval of Insurance Products (widened to all approvals)'),
 'oil_energy_market':('Ours','no standard heading'),'accumulated_losses':('CMA','Accumulated Losses'),'emergency_event':('CMA','Emergency Events'),
 'results':('CMA','Financial Results; Fair Value and Revaluation'),'financial_impact':('CMA','Previously Announced Developments'),
 'expansion':('IPTC','new product or service (medtop:20000205)'),'project_operations':('CMA','Projects'),
 'pif_sovereign':('Ours','no standard heading'),'company_notice':('Ours','no standard heading'),
}
