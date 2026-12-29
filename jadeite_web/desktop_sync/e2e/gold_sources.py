# -*- coding: utf-8 -*-
"""كل مصدرٍ لسعر الذهب: يعمل الآن؟ وأسعارها متقاربة؟ (يحتاج الإنترنت)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gold_price as g
got = {}
for name, fn in g.SOURCES:
    try:
        got[name] = round(fn(), 2); print("✔", name, got[name])
    except Exception as e:
        print("✘", name, type(e).__name__, getattr(e, "code", ""), str(e)[:120])
near = not got or max(got.values()) < min(got.values()) * 1.05
print("الأسعار متقاربة" if near else "أسعارٌ متباعدة!")
sys.exit(0 if len(got) >= 2 and near else 1)
