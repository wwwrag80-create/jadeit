# -*- coding: utf-8 -*-
"""2.04 ← 2.06: الجهاز طبيعي — لا نافذة «السماح» ولا منع نوم (الرابط على الجوال يعمل من محفوظاته والجهاز نائم).
كان في 2.04 «لا أريد الشاشة مضاءة ٢٤ ساعة — البطارية تخرب»:
  • الشاشة تنطفئ طبيعياً دائماً (لا ES_DISPLAY_REQUIRED ولا DisplayRequired) — والرابط يعمل في الخلفية ما دام الشاحن موصولاً
    (طلب طاقة باسم البرنامج: النظام يعمل ولا يُجمَّد)؛
  • على البطارية الجهاز طبيعي: يُلغى الطلب، والغطاء عليها «سكون» (يُعاد مرة) — ويتبع وصل الشاحن وفصله كل دقيقة؛
  • «السكون الحديث» (انطفاء الشاشة يُنيم الجهاز): «🔓 السماح» مرةً يضبط إعداد ويندوز PlatformAoAcOverride = 0 (وإسباتٌ بعد
    ساعة على البطارية)، ثم إعادة تشغيلٍ مرة — فتنطفئ الشاشة والجهاز يعمل والرابط معه."""
import ast, io, os, re, sys, textwrap, types

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")
methods = {m.name: m for m in cls.body if isinstance(m, ast.FunctionDef)}


def member(name):
    node = methods.get(name) or next(m for m in cls.body if isinstance(m, ast.Assign)
                                     and getattr(m.targets[0], "id", "") == name)
    return textwrap.dedent(ast.get_source_segment(src, node))


def module_src(name):
    node = next(n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name == name)
                or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets)))
    return ast.get_source_segment(src, node)


WIN = types.SimpleNamespace(platform="win32")

# ═══ ١) إعداد ويندوز: «السكون الحديث» معطّل؟ ═══
OUT = {}
env = {"sys": WIN, "re": re, "live_run_capture": lambda cmd, timeout=30, env=None: (OUT.setdefault("cmds", []).append(cmd),
                                                                                    OUT["v"])[1]}
for fn in ("LIVE_AOAC_KEY", "LIVE_AOAC_VALUE", "live_aoac_override", "live_disable_modern_standby_cmds"):
    exec(module_src(fn), env)
ov = env["live_aoac_override"]
OUT["v"] = (0, "\nHKEY_LOCAL_MACHINE\\SYSTEM\\CurrentControlSet\\Control\\Power\n"
               "    PlatformAoAcOverride    REG_DWORD    0x0\n")
assert ov() is True and OUT["cmds"][-1] == ["reg", "query", r"HKLM\SYSTEM\CurrentControlSet\Control\Power", "/v",
                                            "PlatformAoAcOverride"]
OUT["v"] = (0, "    PlatformAoAcOverride    REG_DWORD    0x1\n")
assert ov() is False
OUT["v"] = (1, "ERROR: The system was unable to find the specified registry key or value.")
assert ov() is False, "لا قيمة: السكون الحديث كما هو"
OUT["v"] = (None, "")
assert ov() is None, "تعذّرت القراءة"
linux = dict(env, sys=types.SimpleNamespace(platform="linux"))
exec(module_src("live_aoac_override"), linux)
assert linux["live_aoac_override"]() is None
cmds = env["live_disable_modern_standby_cmds"]()
assert cmds[0] == ["reg", "add", r"HKLM\SYSTEM\CurrentControlSet\Control\Power", "/v", "PlatformAoAcOverride", "/t",
                   "REG_DWORD", "/d", "0", "/f"]
assert ["powercfg", "/setdcvalueindex", "SCHEME_CURRENT", "SUB_SLEEP", "HIBERNATEIDLE", "3600"] in cmds, \
    "وعلى البطارية إسباتٌ بعد ساعة (إن لم يبقَ للجهاز سكون) حمايةً لها"
assert not any(c[1] == "/setacvalueindex" for c in cmds), "الشاحن كما هو"
print("✔ إعداد ويندوز PlatformAoAcOverride يُقرأ (0 معطّل، 1 أو غيابه لا، تعذّر القراءة لا يُعرف)، وأوامر تعطيله "
      "(وإسبات البطارية بعد ساعة)")

# ═══ ٢) التعطيل بإذن ويندوز ═══
import ctypes
SHELL = {"rc": 42, "after": True}
had = getattr(ctypes, "windll", None)
ctypes.windll = types.SimpleNamespace(shell32=types.SimpleNamespace(
    ShellExecuteW=lambda *a: (SHELL.setdefault("args", a), SHELL["rc"])[1]))
try:
    STATE = {"v": False}
    denv = {"sys": WIN, "time": __import__("time"), "live_disable_modern_standby_cmds": env["live_disable_modern_standby_cmds"],
            "live_aoac_override": lambda: STATE["v"]}
    exec(module_src("live_disable_modern_standby"), denv)
    dis = denv["live_disable_modern_standby"]

    def flip(*a):
        SHELL["args"] = a
        STATE["v"] = True
        return 42
    ctypes.windll.shell32.ShellExecuteW = flip
    assert dis(wait=3) == (True, "") and SHELL["args"][1] == "runas" and SHELL["args"][2] == "cmd.exe"
    assert "reg add" in SHELL["args"][3] and "PlatformAoAcOverride" in SHELL["args"][3]
    assert dis(wait=1) == (True, ""), "معطّلٌ أصلاً: لا إذن يُطلب"
    STATE["v"] = False
    ctypes.windll.shell32.ShellExecuteW = lambda *a: 5
    assert dis(wait=1) == (False, "لم يُعطَ إذن ويندوز")
finally:
    if had is None:
        del ctypes.windll
    else:
        ctypes.windll = had
print("✔ «🔓 السماح» يطلب إذن ويندوز (UAC) مرةً ويضبط الإعداد — ورفض الإذن فشلٌ بسببه")

# ═══ ٣) (2.06) الجهاز طبيعي: لا نافذة «السماح» ولا إذن، ولا يبقى شغّالاً على الشاحن ═══
CALLS, BATT = [], [None]
ns = {"sys": WIN, "live_keep_awake": lambda on, display=False: CALLS.append(("awake", on, display)),
      "live_power_request": lambda on, display=False: (CALLS.append(("req", on, display)), ())[1],
      "live_on_battery": lambda: BATT[0]}
exec("class A:\n" + textwrap.indent(member("live_awake_apply") + "\n" + member("live_standby_done"), "    ") + '''
    def live_awake_notice(self, ok, force=False):
        CALLS.append(("notice", ok, force))
''', dict(ns, CALLS=CALLS), ns)
a = ns["A"]()
a._live = {"server": object(), "power_ok": True}
assert a.live_standby_done((True, False)) is True and a._live["aoac_override"] is False
assert CALLS == [("awake", False, False), ("req", False, False)], "سكونٌ حديث: لا نافذة «السماح» — والطلب يُلغى"
assert not any(c[0] == "notice" for c in CALLS)
print("✔ (2.06) لا نافذة «السماح» ولا إذن ويندوز، ولا منع نوم على الشاحن ولا البطارية")

tick = member("live_auto_tick")
assert "live_keep_awake(" not in tick and "live_wake_arm" not in tick and "LIVE_POWER_RECHECK_SECS" not in tick
assert "tk_background(self, live_standby_probe" not in member("start_live_view")
for name in ("live_standby_done", "live_power_auto", "start_live_view", "live_auto_tick", "live_check_power"):
    assert "live_awake_notice(" not in member(name) and "live_restart_offer(" not in member(name), name
auto = member("live_power_auto")
assert "if load_ui_prefs().get(self.LIVE_POWER_NORMAL_PREF):" in auto and auto.index("live_wake_disarm()") < \
    auto.index("live_power_normal_cmds()"), "مرةً واحدة: مهمة الإيقاظ تُحذف والطاقة لطبيعة ويندوز"
assert "elevate=True" not in auto and "runas" not in auto
summary = member("live_state_summary")
assert "💤 الجهاز طبيعي (ينام كعادته)" in summary and "🔓 السماح" not in summary and "يُوقَظ الجهاز" not in summary
print("✔ ما ضبطته النسخ السابقة (الغطاء والنوم ومهمة الإيقاظ) يُعاد لطبيعة ويندوز مرةً بلا إذن، والمدير يرى «الجهاز طبيعي»")

# ═══ ٤) (2.06) ضغط الصفحات ═══
import gzip, collections, hashlib, threading, json, datetime
env2 = {"re": re, "time": types.SimpleNamespace(sleep=lambda s: None), "threading": threading, "sys": sys,
        "hashlib": hashlib, "json": json, "datetime": datetime, "LIVE_SW_JS": "x", "os": os, "APP_VERSION": "x"}
for fn in ("live_escape", "live_same", "live_key_hash"):
    exec(module_src(fn), env2)
LVS = ast.get_source_segment(src, next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "LiveViewServer"))
exec(LVS, env2)
srv = env2["LiveViewServer"]("k1", collections.deque())
big = ("<p>" + "ذهب " * 2000 + "</p>").encode("utf-8")      # (2.07) الحدّ 1400 بايت
GZ = b"GET /?k=k1 HTTP/1.1\r\nHost: x\r\nAccept-Encoding: gzip, deflate, br\r\n\r\n"
body, hd = srv.compress(GZ, 200, big, ())
assert dict(hd)["Content-Encoding"] == "gzip" and gzip.decompress(body) == big and len(body) * 10 < len(big)
body, hd = srv.compress(GZ, 200, b'{"a":' + b"1," * 900 + b'2}', (("Content-Type", "application/json; charset=utf-8"),))
assert dict(hd)["Content-Encoding"] == "gzip"
assert srv.compress(GZ.replace(b"gzip, ", b""), 200, big, ()) == (big, ()), "المتصفح لا يقبل الضغط: كما هو"
assert srv.compress(GZ, 200, b"<p>small</p>", ()) == (b"<p>small</p>", ()), "الصغير كما هو"
assert srv.compress(GZ, 404, big, ()) == (big, ())
font = (("Content-Type", "font/ttf"),)
assert srv.compress(GZ, 200, big, font) == (big, font), "الخط كما هو"
assert "body, headers = self.compress(data, status, body, headers)" in LVS
print(f"✔ (2.06) ضغط الصفحات والبيانات (gzip) لمن يقبله: صفحةٌ تجريبية من {len(big)//1024} ك.ب إلى أقل من عُشرها")

# ═══ ٥) (2.06) الجوال يحفظ كل الفترات بكل صفحاتها ═══
assert member("LIVE_PREFETCH_DETAIL").strip().startswith("LIVE_PREFETCH_DETAIL = 10 ** 6")
print("✔ (2.06) قائمة الصفحات: كل الفترات بكل صفحاتها الفرعية")
print("\n✅ 2.06: الجهاز طبيعي (بلا «السماح» ولا منع نوم) والجوال يحفظ كل شيء مضغوطاً")
