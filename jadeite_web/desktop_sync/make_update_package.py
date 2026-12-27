# -*- coding: utf-8 -*-
"""
يصنع حزمة التحديث السريع (‎.jup) لبرنامج جاديت — نسخة العميل أو المدير أو كلتيهما.

الحزمة ملف zip صغير (أقل من ميجا) فيه:
  manifest.json : النوع (client/admin)، الإصدار، مستوى exe المطلوب (HOT_RUNTIME)، الملف الرئيسي،
                  بصمة SHA-256 لكل ملف (وسجل RELEASE_NOTES_AR.json يبقى في المشروع: لا يظهر عند التحديث منذ 2.15)
  ملفات البرنامج: الملف الرئيسي + gold_price.py + scale_reader.py + الشعار والأيقونة

برنامج exe (من 1.67.0) يثبّتها من زر «⬆️ تحديث» في ثوانٍ: بايثون والمكتبات والخطوط في exe نفسه،
فلا يلزم إلا ملفات البرنامج. حزمة العميل لا تحمل ملف المدير ولا أي مفتاح سري.

الاستخدام (من داخل مجلد desktop_sync):
    python make_update_package.py client        ← dist/Jadeite-Client-<الإصدار>.jup
    python make_update_package.py admin         ← dist/Jadeite-Admin-<الإصدار>.jup
    python make_update_package.py both
خيارات:  --out <مجلد>      --allow-no-notes (بلا «ما الجديد» لهذا الإصدار)
"""
import argparse
import ast
import datetime
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

KINDS = {"client": ("rageh-CLIENT.py", "Jadeite-Client"), "admin": ("rageh-1-34-14-cloud.py", "Jadeite-Admin")}
# (2.17.3) ملف البدء في الحزمة: يشغّل البرنامج من ترجمته المحفوظة بجانبه. exe يشغّل ملف البدء بـ runpy فيُترجَم ما فيه عند كل
# فتح — وكان البرنامج كله (٤٨ ألف سطر: ثوانٍ على جهاز المصنع). الترجمة تُستعمل إن طابقت إصدار بايثون وبصمتي المصدر والمحتوى
LAUNCHERS = {"client": "start_client.py", "admin": "start_admin.py"}
LAUNCHER_CODE = '''# -*- coding: utf-8 -*-
"""ملف البدء: يشغّل البرنامج (@ENTRY@) من ترجمته المحفوظة، ويترجمه مرةً واحدة إن لم توجد أو تغيّر ملفه"""
import hashlib
import importlib.util
import marshal
import os


def program_code(path):
    with open(path, "rb") as f:
        data = f.read()
    head = b"JDC1" + importlib.util.MAGIC_NUMBER + hashlib.sha256(data).digest()
    try:
        with open(path + "c", "rb") as f:
            saved = f.read()
        blob = saved[len(head) + 32:]
        if saved.startswith(head) and hashlib.sha256(blob).digest() == saved[len(head):len(head) + 32]:
            return marshal.loads(blob)
    except Exception:
        pass
    code = compile(data, path, "exec", dont_inherit=True)
    tmp = f"{path}c.{os.getpid()}.tmp"
    try:
        blob = marshal.dumps(code)
        with open(tmp, "wb") as f:
            f.write(head + hashlib.sha256(blob).digest() + blob)
        os.replace(tmp, path + "c")
    except OSError:
        pass
    return code


__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "@ENTRY@")
exec(program_code(__file__), globals())
'''
EXTRA_FILES = ("gold_price.py", "scale_reader.py", "jadeite_logo.png", "jadeite.ico")
NOTES_FILE = "RELEASE_NOTES_AR.json"
SECRET_PATTERNS = (
    re.compile(rb"sb_secret_[A-Za-z0-9_-]{8,}"),
    re.compile(rb"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]*c2VydmljZV9yb2xl[A-Za-z0-9_-]*\.[A-Za-z0-9_-]{10,}"),
)


class PackageError(Exception):
    pass


def _read(name):
    with open(os.path.join(HERE, name), "rb") as f:
        return f.read()


def source_value(text, name):
    m = re.search(rf'^{name}\s*=\s*"?([\w.]+)"?', text, re.M)
    if not m:
        raise PackageError(f"لم يُعثر على {name} في الملف الرئيسي")
    return m.group(1)


def release_notes(version, allow_missing=False, keep=12):
    """«ما الجديد» لهذا الإصدار وما قبله (الأحدث أولاً) — من RELEASE_NOTES_AR.json"""
    path = os.path.join(HERE, NOTES_FILE)
    notes = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            notes = json.load(f)
    if version not in notes and not allow_missing:
        raise PackageError(f"أضف «ما الجديد» للإصدار {version} في {NOTES_FILE} (أو --allow-no-notes)")
    vt = lambda v: tuple(int(x) for x in v.split("."))
    picked = sorted((v for v in notes if vt(v) <= vt(version)), key=vt, reverse=True)[:keep]
    return {v: notes[v] for v in picked}


def build_package(kind, out_dir=None, allow_missing_notes=False, regenerate_client=True):
    """يصنع الحزمة ويرجع مسارها. يتوقف بـPackageError عند أي خلل (لا حزمة ناقصة أبداً)."""
    if kind not in KINDS:
        raise PackageError(f"نوع غير معروف: {kind}")
    entry, prefix = KINDS[kind]
    if kind == "client" and regenerate_client:
        r = subprocess.run([sys.executable, "make_client_build.py"], cwd=HERE, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if r.returncode != 0:
            raise PackageError("تعذّر توليد نسخة العميل:\n" + (r.stdout + r.stderr)[-800:])
    text = _read(entry).decode("utf-8")
    version = source_value(text, "APP_VERSION")
    runtime = int(source_value(text, "HOT_RUNTIME"))
    if kind == "client":
        if not re.search(r"^IS_ADMIN_BUILD = False", text, re.M) or \
                not re.search(r'^SUPABASE_SECRET_KEY = ""', text, re.M):
            raise PackageError("rageh-CLIENT.py ليس نسخة عميل صحيحة (علم النوع أو المفتاح)")
    elif not re.search(r"^IS_ADMIN_BUILD = True", text, re.M):
        raise PackageError("rageh-1-34-14-cloud.py ليس مضبوطاً كنسخة مدير")
    names = [entry] + list(EXTRA_FILES)
    files, blobs = {}, {}
    if kind == "admin":
        # (2.10) حزمة العملاء بالإصدار نفسه داخل حزمة المدير: يثبّتها المدير ثم «📢 نشر للعملاء» من برنامجه
        cpath = build_package("client", out_dir, allow_missing_notes, regenerate_client)
        with open(cpath, "rb") as f:
            cdata = f.read()
        with zipfile.ZipFile(io.BytesIO(cdata)) as czf:
            cver = json.loads(czf.read("manifest.json"))["version"]
        if cver != version:
            raise PackageError(f"إصدار حزمة العملاء ({cver}) غير إصدار المدير ({version})")
        files["client.jup"] = hashlib.sha256(cdata).hexdigest()
        blobs["client.jup"] = cdata
    for name in names + [LAUNCHERS[kind]]:
        data = LAUNCHER_CODE.replace("@ENTRY@", entry).encode("utf-8") if name == LAUNCHERS[kind] else _read(name)
        for pat in SECRET_PATTERNS:
            if pat.search(data):
                raise PackageError(f"مفتاح سري داخل {name} — لا تُصنع الحزمة")
        if name.endswith(".py"):
            ast.parse(data.decode("utf-8"), name)
        files[name] = hashlib.sha256(data).hexdigest()
        blobs[name] = data
    release_notes(version, allow_missing_notes)          # السجل يُكتب لكل إصدار — ولا يُحمل في الحزمة (2.15: لا يظهر عند التحديث)
    manifest = {"format": "jadeite-update", "format_version": 1, "app": "Jadeite", "kind": kind,
                "version": version, "runtime": runtime, "entry": LAUNCHERS[kind], "files": files,
                "notes": {},
                "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
    out_dir = out_dir or os.path.join(HERE, "dist")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{prefix}-{version}.jup")
    tmp = out + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=1))
        for name in blobs:
            zf.writestr(name, blobs[name])
    os.replace(tmp, out)
    return out


def main():
    ap = argparse.ArgumentParser(description="حزمة التحديث السريع ‎.jup")
    ap.add_argument("target", choices=("client", "admin", "both"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--allow-no-notes", action="store_true")
    args = ap.parse_args()
    kinds = ("client", "admin") if args.target == "both" else (args.target,)
    try:
        for kind in kinds:
            path = build_package(kind, args.out, args.allow_no_notes)
            with zipfile.ZipFile(path) as zf:
                man = json.loads(zf.read("manifest.json"))
            print(f"✔ {os.path.relpath(path, HERE)}  ({os.path.getsize(path) // 1024} كيلوبايت) — "
                  f"الإصدار {man['version']}، {len(man['files'])} ملفات، مستوى exe {man['runtime']}")
    except PackageError as e:
        print(f"✘ {e}")
        sys.exit(1)
    if "client" in kinds:
        print("   حزمة العملاء: أرسلها لهم — زر «⬆️ تحديث» ← اختيار الحزمة ← تحديث الآن (ثوانٍ).")
    if "admin" in kinds:
        print("   ⚠️ حزمة المدير لك وحدك — لا تسلّمها لأي عميل. وفيها حزمة العملاء: «📢 نشر للعملاء» من برنامج المدير.")


if __name__ == "__main__":
    main()
