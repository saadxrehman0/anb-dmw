# Sector tables 8 Dec 2026 (TREE B4.4 sector fallback). Inputs: Market Database sector tabs, Close.
# name: (close 7 Dec, close 8 Dec, close 31 Dec 2025)
S={'Energy':(5130.89,5131.43,4545.15),'Materials':(4668.62,4637.24,4943.15),'Capital Goods':(12361.04,12293.92,14929.93),
'Commercial & Professional Svc':(2797.09,2789.99,4034.81),'Transportation':(3684.08,3648.81,4936.44),
'Consumer Durables & Apparel':(2869.87,2858.24,3536.37),'Consumer Services':(3114.64,3145.00,3521.91),
'Media and Entertainment':(6328.86,6225.06,16204.73),'Consumer Discretionary Distribution & Retail':(7081.05,7081.39,7437.36),
'Consumer Staples Distribution & Retail':(4739.54,4796.10,5704.27),'Food & Beverages':(4140.66,4124.95,4346.55),
'Household & Personal Products':(4250.69,4271.41,4568.37),'Health Care Equipment & Svc':(7870.15,7949.08,9868.07),
'Pharma, Biotech & Life Science':(3825.36,3844.63,4373.02),'Banks':(11998.79,11900.22,12255.19),
'Financial Services':(4378.44,4344.39,5404.05),'Insurance':(8512.25,8503.60,7446.71),'Software & Services':(53681.87,54029.89,58137.42),
'Telecommunication Services':(8163.75,8109.31,8762.59),'Utilities':(7070.09,7064.87,7283.40),'REITs':(2496.35,2507.58,2921.67),
"Real Estate Mgmt & Dev't":(2783.68,2785.32,2877.48)}
assert len(S)==22
R=sorted(((n,c8,(c8/c7-1)*100,(c8/c31-1)*100) for n,(c7,c8,c31) in S.items()),key=lambda x:-x[2])
for n,c,d,y in R: print(f"{n:45s} {c:10,.2f} {d:6.2f}% {y:7.2f}%")
