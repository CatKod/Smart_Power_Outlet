import inspect
from kipi.sources.registry import load_board
board = load_board(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\source\SmartOutlet_v2_gate6.epro2')
print("Board type:", type(board))
print("Board attrs:", [a for a in dir(board) if not a.startswith('_')])
print("Title:", getattr(board, 'title', None))
print("Stackup:", getattr(board, 'stackup', None))
if hasattr(board, 'stackup') and board.stackup:
    st = board.stackup
    print("Stackup attrs:", [a for a in dir(st) if not a.startswith('_')])
    for ly in getattr(st, 'layers', []):
        print("  Layer:", ly)
    print("Assumptions/warnings:", getattr(st, 'assumptions', None), getattr(st, 'warnings', None), getattr(board, 'warnings', None))
print("Copper layers:", len(getattr(board, 'copper_layers', []) or []))
print("Nets:", len(getattr(board, 'nets', {}) or {}))
print("Parts:", len(getattr(board, 'parts', {}) or {}))
print("Vias:", len(getattr(board, 'vias', []) or []))
