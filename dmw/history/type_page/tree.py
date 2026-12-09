import re
FAM=[('Earnings and performance',['results','accumulated_losses','financial_impact','tax_tariff_impact']),
 ('Shareholders and capital',['dividend','capital_change','ipo_listing','market_transfer','general_assembly']),
 ('Deals',['acquisition','divestment','jv_partnership','mou','real_estate_deal','termination']),
 ('Contracts',['contract_award','contract_signed']),
 ('Financing and credit',['bank_facility','debt_issue','credit_rating']),
 ('Operations',['project_operations','expansion','emergency_event']),
 ('Governance and legal',['board_mgmt','legal_dispute','company_notice']),
 ('Regulation',['regulator_action','license_approval']),
 ('Market and sector',['market_flows','index_change','sector_stats','oil_energy_market','pif_sovereign'])]
GOV=r'Ministry|Authority|Municipality|University|Hospital|Medical City|Royal Commission|government|National Center|\bFund\b|Commission|Armed Forces|Health Cluster|Council|\bSEC\b|Saudi Electricity|Aramco|\bSWCC\b|Water Authority|Holding|Expo|Diriyah|NEOM|Red Sea Global|ROSHN|Qiddiya'
GOV=r'Ministry|Authority|Municipality|University|Hospital|Medical City|Royal Commission|government|National Center|\bFund\b|Commission|Armed Forces|Health Cluster|Council|Saudi Electricity|Aramco|NEOM|Red Sea Global|ROSHN|Qiddiya|Diriyah|Expo 2030|Health Affairs|KFSHRC|National Guard'
SUB={
 'contract_award':[('Government or state client',GOV),('Private client',r'.')],
 'contract_signed':[('Government or state client',GOV),('Private client',r'.')],
 'bank_facility':[('Renewal or amendment',r'renew|amend|reschedul|increase'),('New facility',r'.')],
 'acquisition':[('Completed',r'complet|finali[sz]|closed'),('Agreed or planned',r'.')],
 'real_estate_deal':[('Lease',r'\blease'),('Sale',r'\bsell|\bsold|\bsale'),('Purchase',r'.')],
 'market_flows':[('Ownership levels',r'ownership'),('Weekly or monthly flows',r'.')],
 'board_mgmt':[('Appointment or resignation',r'appoint|resign|\bCEO\b|chairman|managing director|step down'),('Board decision',r'.')],
}
def sub(t,text):
    for name,p in SUB.get(t,[]):
        if re.search(p,text): return name
    return None
