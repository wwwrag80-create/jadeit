# -*- coding: utf-8 -*-
"""الرابط كما يراه شخصٌ غريب: مفاتيح مخمَّنة، ومسارات خارج البرنامج، ونماذج من موقعٍ آخر، وطلبات ضخمة أو ناقصة أو بطيئة — لا بيانات تخرج
ولا عملية تُسجَّل، والرابط يبقى يعمل لصاحبه.
    python e2e/link_attack_e2e.py <desktop_sync> <out> <build> 1366x768+0+0 A <CID>      (HOME نظيف، تحت xvfb)"""
import os, re, socket, sys, threading, time
exec(compile(open(os.path.join(sys.argv[1], "e2e", "link_live_e2e.py"), encoding="utf-8").read().split("PUSHED = []")[0], "head", "exec"))
srv, PORT = start(); app._live_tick(); SECRETS = ("أحمد الصائغ", "زبون الرابط", "88001", "50.00", "48.50")
done, rows0 = [], db("SELECT COUNT(*) FROM invoices")[0][0]


def raw(data, secs=6.0):
    s = socket.create_connection(("127.0.0.1", PORT), 5); s.settimeout(secs); out = b""
    try:
        s.sendall(data)
        while True:
            c = s.recv(65536)
            if not c: break
            out += c
    except OSError: pass
    finally: s.close()
    return out


def http(path, method="GET", body="", key=None, **h):
    head = "".join(f"{k.replace('_', '-')}: {v}\r\n" for k, v in {"Host": "x.ts.net", **h}.items())
    if body: head += f"Content-Type: application/x-www-form-urlencoded\r\nContent-Length: {len(body.encode())}\r\n"
    out = raw(f"{method} {path} HTTP/1.1\r\n{head}\r\n{body}".encode())
    m = re.match(rb"HTTP/1.1 (\d+)", out); hd, _, bd = out.partition(b"\r\n\r\n")
    if b"content-encoding: gzip" in hd.lower():
        import gzip; bd = gzip.decompress(bd)
    return int(m[1]) if m else 0, hd.decode("latin-1"), bd.decode("utf-8", "replace")


def attack():
    try:
        P = mod.LIVE_PATH_PREFIX; good = f"{P}/m/{KEY}/"
        st, _h, page = http(good); done.append((st == 200 and "رابط" in page, f"صاحب الرابط يدخل ({st})"))
        t = time.time(); bad = {}
        paths = ["/", "/?k=", "/?k=x", f"{P}/m/x/", f"{P}/m/{KEY[:-1]}/", f"{P}/m/{KEY}%00/", "/../../etc/passwd", "/..%2f..%2fwindows/win.ini", "/Data/client.db", "/admin_secret.key", "/m//", "/ver", f"{P}/m/{KEY.upper()}/?v=khayas",
                 "//evil.com/", "/%2e%2e/%2e%2e/", "/m/" + "a" * 4000 + "/", f"{P}/m/' OR 1=1--/"]
        res = [None] * len(paths)
        def one(i): res[i] = http(paths[i])
        th = [threading.Thread(target=one, args=(i,)) for i in range(len(paths))]; [x.start() for x in th]; [x.join() for x in th]
        for p, (s, _hd, b) in zip(paths, res):
            if s == 200 or any(x in b for x in SECRETS): bad[p] = (s, b[:80])
        done.append((not bad, f"{len(paths)} مفتاحٍ ومسارٍ خاطئ: كلها مرفوضة بلا بيانات {bad}"))
        for v in ("../../etc/passwd", "<script>alert(1)</script>", "' OR 1=1--", "khayas\r\nX: y"):
            from urllib.parse import quote
            s, hd, b = http(good + "?v=" + quote(v)); done.append((s in (200, 302, 303, 404) and "<script>alert(1)" not in b and "\nX: y" not in hd, f"قيمةٌ خبيثة في العنوان {v[:22]!r}: {s} بلا تنفيذ"))
        f = "a=journal&je_from=%D8%B2&amount=5"
        for title, kw in (("بلا رمز النموذج", {}), ("من موقعٍ آخر", dict(Origin="https://evil.com")), ("cross-site", dict(Sec_Fetch_Site="cross-site"))):
            s, _hd, b = http(good, "POST", f, **kw); done.append((s == 403, f"نموذجٌ {title}: مرفوض ({s})"))
        for title, data in (("رأسٌ ضخم", b"GET / HTTP/1.1\r\nX: " + b"a" * 20000 + b"\r\n\r\n"), ("طريقةٌ غريبة", b"DELETE / HTTP/1.1\r\n\r\n"), ("قمامة", os.urandom(300) + b"\r\n\r\n"),
                            ("طولٌ كاذب", b"POST / HTTP/1.1\r\nContent-Length: 99999999999\r\n\r\n"), ("طولٌ سالب", b"POST / HTTP/1.1\r\nContent-Length: -5\r\n\r\n")):
            o = raw(data); done.append((not o or 400 <= int(o.split(b" ")[1]) < 500, f"{title}: {o[:24]!r}"))
        slow = []
        for _ in range(60):
            try: s = socket.create_connection(("127.0.0.1", PORT), 5); s.sendall(b"GET / HTTP/1.1\r\nX"); slow.append(s)
            except OSError: pass
        t0, freed = time.time(), None
        while time.time() - t0 < 45:                                       # كلٌّ يرسل حرفاً كل ثانيتين ليبقى معلّقاً
            for s in slow:
                try: s.sendall(b"a")
                except OSError: pass
            try:
                st = http(good)[0]
                if st == 200: freed = time.time() - t0; break
            except OSError: pass
            time.sleep(2)
        done.append((freed is not None, f"60 اتصالاً معلّقاً عمداً: صاحب الرابط يدخل بعد {freed and round(freed)} ث")); [s.close() for s in slow]
    except Exception as e:
        import traceback; done.append((False, "عطل الاختبار " + traceback.format_exc()[-500:]))
    done.append(None)


threading.Thread(target=attack, daemon=True).start(); END = time.time() + 120
while (not done or done[-1] is not None) and time.time() < END:
    pump(0.05)
for r in done:
    if r: ok(*r)
ok(db("SELECT COUNT(*) FROM invoices")[0][0] == rows0, "ولا حركة سُجّلت من كل ذلك")
print(f"ATTACK {sum(results)}/{len(results)}", flush=True); os._exit(0 if all(results) else 1)
