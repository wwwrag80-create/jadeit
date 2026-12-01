# -*- coding: utf-8 -*-
"""2.04 «لا أريد الشاشة مضاءة ٢٤ ساعة — البطارية تخرب»:
  • الشاشة تنطفئ طبيعياً دائماً (لا ES_DISPLAY_REQUIRED ولا DisplayRequired) — والرابط يعمل في الخلفية ما دام الشاحن موصولاً
    (طلب طاقة باسم البرنامج: النظام يعمل ولا يُجمَّد)؛
  • على البطارية الجهاز طبيعي: يُلغى الطلب، والغطاء عليها «سكون» (يُعاد مرة) — ويتبع وصل الشاحن وفصله كل دقيقة؛
  • «السكون الحديث» (انطفاء الشاشة يُنيم الجهاز): «🔓 السماح» مرةً يضبط إعداد ويندوز PlatformAoAcOverride = 0 (وإسباتٌ بعد
    ساعة على البطارية)، ثم إعادة تشغيلٍ مرة — فتنطفئ الشاشة والجهاز يعمل والرابط معه."""
import ast, io, re, sys, textwrap, types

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

# ═══ ٣) التطبيق في البرنامج ═══
CALLS, BATT = [], [None]
ns = {"sys": WIN, "live_keep_awake": lambda on, display=False: CALLS.append(("awake", on, display)),
      "live_power_request": lambda on, display=False: (CALLS.append(("req", on, display)), (1, 3))[1],
      "live_on_battery": lambda: BATT[0]}
exec("class A:\n" + textwrap.indent(member("live_awake_apply") + "\n" + member("live_standby_done"), "    ") + '''
    def live_awake_notice(self, ok, force=False):
        CALLS.append(("notice", ok, force))
''', dict(ns, CALLS=CALLS), ns)
a = ns["A"]()
a._live = {"server": object(), "power_ok": True}
assert a.live_standby_done((True, False)) is True and a._live["aoac_override"] is False
assert CALLS == [("awake", True, False), ("req", True, False), ("notice", True, True)], \
    "سكونٌ حديث لم يُعطَّل: الطلب (بلا شاشة) ثم نافذة «السماح»"
CALLS.clear()
a.live_standby_done((True, True))
assert ("notice", True, True) not in CALLS, "عُطّل (ينتظر إعادة التشغيل): لا نافذة كل مرة"
CALLS.clear()
a.live_standby_done((False, True))
assert CALLS == [("awake", True, False), ("req", True, False)] and a._live["modern_standby"] is False
assert not any(c[0] in ("awake", "req") and c[2] for c in CALLS), "لا شاشة مضاءة أبداً"
print("✔ نوع الجهاز وإعداده: «سكونٌ حديث» لم يُعطَّل ← نافذة «السماح»؛ والطلب دائماً بلا شاشة")

tick = member("live_auto_tick")
assert tick.index("on_ac = live_on_battery() is not True") < tick.index("self.live_awake_apply(None)") \
    < tick.index("live_keep_awake(on_ac)"), "كل دقيقة: الشاحن وُصل أو فُصل ← الطلب يتبعه، وإلا يُؤكَّد"
notice = member("live_awake_notice")
for need in ("الشاشة تنطفئ طبيعياً — والرابط يعمل في الخلفية ما دام الشاحن موصولاً",
             "على البطارية الجهاز طبيعي: ينام كعادته حمايةً للبطارية", "هذا الجهاز «سكونٌ حديث»",
             "live_disable_modern_standby()", "self.live_restart_offer()", "أعد تشغيل الجهاز مرةً واحدة"):
    assert need in notice, need
offer = member("live_restart_offer")
assert '["shutdown", "/r", "/t", "60", "/c"' in offer and offer.index("messagebox.askyesno(") < offer.index("shutdown"), \
    "إعادة التشغيل بموافقةٍ صريحة وبعد دقيقة"
auto = member("live_power_auto")
assert "dc_restore = not load_ui_prefs().get(self.LIVE_DC_RESTORE_PREF)" in auto and "_PWR_DC_RESTORE" in auto
assert "save_ui_pref(self.LIVE_DC_RESTORE_PREF, True)" in auto, "الغطاء على البطارية يُعاد «سكون» مرةً واحدة"
assert module_src("_PWR_DC_SETTINGS") == "_PWR_DC_SETTINGS = ()"
assert "tk_background(self, live_standby_probe, self.live_standby_done)" in member("start_live_view")
summary = member("live_state_summary")
assert "🔋 على البطارية: الجهاز طبيعي (ينام كعادته)" in summary and "⏳ يلزم إعادة تشغيل الجهاز مرة" in summary
print("✔ كل دقيقة يتبع الشاحن، والبطارية طبيعية (غطاؤها «سكون» مرةً)، ونافذة «السماح» وإعادة التشغيل بموافقة، "
      "والمدير يرى الحال")
print("\n✅ 2.04: الشاشة تنطفئ طبيعياً والرابط في الخلفية على الشاحن سليم")
