"""The PowerPoint finish step (TREE R1.4, A2b) on whatever machine the run is on: insert the Technicals slides,
save the finished deck and a PDF. Picks finish_decks_mac.py (PowerPoint for Mac) or finish_decks_windows.py
(PowerPoint for Windows) and passes its arguments through unchanged.
On a machine with neither (Linux, the cloud, tests): prints a FAIL line and exits 1; the run alerts and goes on
with the decks as built.
Usage: python3 dmw/output/finish_decks.py <built deck.pptx> <technicals.pptx or -> <out dir> [--tech-slides 4-5]"""
import os, platform, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if os.environ.get('DMW_NO_POWERPOINT'):                 # tests: never drive the real PowerPoint on a laptop
    print('FAIL finish: PowerPoint switched off (DMW_NO_POWERPOINT, tests); decks stay as built, no PDF'); sys.exit(1)
script = {'Darwin': 'finish_decks_mac.py', 'Windows': 'finish_decks_windows.py'}.get(platform.system())
if not script:
    print(f'FAIL finish: PowerPoint is needed for the finish step and this machine is {platform.system()}; decks stay as built, no PDF')
    sys.exit(1)
sys.exit(subprocess.run([sys.executable, os.path.join(HERE, script), *sys.argv[1:]]).returncode)
