DMW calendar rows. Each line is one event name as printed in the deck calendar. Pick ONE label TYPE/SUB per line, by what the event is.
Lines starting with E are the Event calendar (company corporate actions). Lines starting with C are the Economic calendar (data releases and meetings).

EVENT CALENDAR (types follow ISO 15022 corporate action event codes where one exists)
DV Cash dividend (ISO DVCA): E = eligibility / record date | P = payment / distribution
BO Bonus shares (ISO BONU): E = eligibility
RI Rights issue (ISO RHTS): E = eligibility | S = subscription period (start, end, closing) | R = rump offering or compensation for unsubscribed shares
GM General meeting (ISO XMET): I = EGM for a capital increase | R = EGM for a capital reduction | N = EGM, purpose not stated
RS Results: C = earnings call | D = financial results disclosure
LS Listing: L = listing date | T = upgrade or transfer to TASI (Main Market)
OT Other: C = conference or press conference | B = board meeting | X = blank

ECONOMIC CALENDAR (types = Bloomberg ECOF sector names, plus Energy from Trading Economics; sub-type = whose data or institution it is)
Types: NA National Accounts (GDP, GDP nowcasts) | CP Consumer Prices (CPI, PCE) | PP Producer Prices (PPI, import and export prices) | LM Labor Market (jobs, claims, unemployment, job openings) | EA Economic Activity (industrial production, durable goods, activity indexes) | BC Business Conditions (PMIs and regional manufacturing or business surveys, including their price sub-indexes) | LI Leading Indicators (leading index) | HM Housing Market (home sales, housing index, real estate prices) | RS Retail Sector (retail sales) | CC Consumer Confidence (consumer confidence and consumer expectation surveys) | ES External Sector (trade balance, current account, official reserves) | GS Government Sector (government budget, Treasury bill, note and bond auctions) | MS Monetary Sector (central bank decisions, minutes, statements, central bank reports) | FS Financial Sector (stock market and index changes) | EN Energy (oil inventories, OPEC, energy outlooks) | OT Other (meetings of international bodies, blank)
Sub-types: U = United States | K = Saudi Arabia (KSA) | G = global or international body (OPEC, IMF), whatever prefix is printed | N = country not stated and not implied by an international body

Output: one line per row: <id> <TYPE>/<SUB>   e.g. C79 LM/U
