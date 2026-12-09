# -*- coding: utf-8 -*-
"""(2.11) البرنامج يُترجَم على كل إصدار بايثون مثبّت هنا (3.11 فأحدث): صياغةٌ خاصة بإصدارٍ أحدث من exe العميل
تجعل التحديث السريع يتعطّل عنده بصمت (يُعلَّم معطوباً ويفتح المضمَّن) — فتُكشف هنا قبل أن تصل إليه."""
import os, shutil, subprocess, sys

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
HERE = os.path.dirname(os.path.abspath(__file__))
files = [TARGET, "gold_price.py", "scale_reader.py"]
tried = []
for v in ("3.11", "3.12", "3.13"):
    exe = shutil.which(f"python{v}")
    if not exe:
        continue
    for f in files:
        r = subprocess.run([exe, "-c", "import sys; compile(open(sys.argv[1], encoding='utf-8').read(), sys.argv[1], 'exec')",
                            os.path.join(HERE, f)], capture_output=True, text=True)
        assert r.returncode == 0, f"بايثون {v}: {f}\n{r.stderr[-600:]}"
    tried.append(v)
assert tried, "لا بايثون للفحص"
print(f"✅ البرنامج يُترجَم على بايثون {'، '.join(tried)}")
