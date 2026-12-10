"""The run's clock (TREE A2b, Saad 10 Dec 2026 11:05-11:10 PM PKT). Two days: no results and results.
Times are PKT. Each step: (start, end or None, step name). Saad's own steps are listed for the log only.
Changes Saad asks for after 10:00 are made until the end of the every-minute news check (Saad 11:10 PM)."""

COMMON = [
    ('07:15', '07:35', 'read'),        # read all markets, fill slides 1-3, no deck
    ('07:45', None,    'decks'),       # EN + AR decks to the Desktop
    ('08:00', None,    'news'),        # news check, new items added
    ('08:30', None,    'decks'),
    ('09:00', None,    'news'),
    ('09:30', None,    'asia'),        # Asia sentence, no deck
    ('09:30', '10:00', 'saad_review'),  # Saad reviews, sends files by 10:00
    ('10:00', None,    'decks_files'),  # decks with Saad's files and changes
]
NO_RESULTS = COMMON + [
    ('10:00', '10:15', 'news_live'),   # news every minute, each item written EN + AR as found; Saad's changes
    ('10:15', '10:20', 'finals'),      # late news, finals, PDFs, email, push; PC copies
    ('10:20', '10:25', 'saad_check'),
    ('10:25', '10:30', 'saad_send'),
]
RESULTS = COMMON + [
    ('10:00', '10:30', 'news_live'),   # news and results every minute
    ('10:30', '10:35', 'finals'),
    ('10:35', '10:40', 'saad_check'),
    ('10:40', '10:45', 'saad_send'),
]
SAAD = {'saad_review', 'saad_check', 'saad_send'}


def steps(results_day):
    return RESULTS if results_day else NO_RESULTS
