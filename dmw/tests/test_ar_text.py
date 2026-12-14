"""Arabic text slips in the news pair check (dmw/news/writers.py ar_text). Run: python3 dmw/tests/test_ar_text.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'news'))
from writers import ar_text

assert ar_text('ارتفع صافي ربح الشركة في الربع الثالث 2026 بنسبة 12.5% (تداول)') == []
assert ar_text('أعلن صندوق PIF عن صفقة مع ARAMCO AB (أرقام)') == []          # Latin names and tickers stay
r = ar_text('ارتفع صافي الربح في 3Q26 مقابل 9M25')
assert r == ["AR period label '3Q26': write 'الربع الثالث 2026'", "AR period label '9M25': write 'التسعة أشهر الأولى 2025'"], r
assert ar_text('النصف 1H27')[0].endswith("'النصف الأول 2027'")
assert ar_text('شرکة وطني') == ['AR Persian letter: use the Arabic kaf / yeh']
assert ar_text('ارتفع  السهم') == ['AR double space']
assert ar_text('  ارتفع السهم ') == []                                        # edge spaces are not a slip
print('ALL PASS')
