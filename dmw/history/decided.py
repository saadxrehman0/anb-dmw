"""Date each item's label was decided. hand_types/decided_at.json lists [first item_id, date], oldest first."""
import json, os
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand_types', 'decided_at.json'), encoding='utf-8'))
def decided_at(item_id): return [d for first, d in _D if int(item_id) >= first][-1]
