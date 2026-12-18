import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from capture import capture

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
S, chests, placed, cands = capture('/mnt/user-data/uploads/Kiyamet Dev/saves/Yeni Dünya/region', (-58, -61, -11), (46, 14, 36), None, (2, 16, 8, 28))
for pos, name in chests.items():
    S.nbt[pos] = {'id': name, 'LootTable': 'deadmeridian:chests/gas_station'}
out = os.path.join(ROOT, 'res/data/deadmeridian/structure/gas_station.nbt')
print(S.save(out), 'keep', round(placed / cands, 3))
S.render('/home/claude/prev/gas_station_final.png', yaw=-30, pitch=32)
