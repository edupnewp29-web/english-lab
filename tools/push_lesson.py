"""Upload a daily English lesson (JSON, see LESSON_FORMAT.md) into WJ English Lab's cloud sync.

Usage:  python tools/push_lesson.py daily/20261128-invest.json [more.json ...]

The lesson is merged into englishLab/<sync code>/parts/custom (field "lessons") in the
english-lab-a93d4 Firebase project, the same document the app syncs. The app picks it up on
its next sync and shows it under 今日課.

Config (not in git): .claude/lesson_push.json  {"code": "<24-char sync code>"}
The script signs in anonymously and keeps its refresh token in the same file.
"""
import json, os, sys, time, urllib.request, urllib.error, urllib.parse

API_KEY = "AIzaSyDbVoS8qzHzUSpn1WRuCyPNWyBLN98ab3Y"   # public web key, same as in index.html
PROJECT = "english-lab-a93d4"
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "..", ".claude", "lesson_push.json")
KEEP = 30


def http(method, url, body=None, token=None, form=False):
    data, headers = None, {}
    if body is not None:
        if form:
            data = urllib.parse.urlencode(body).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode() or "{}")
        except Exception:
            return e.code, {}


def load_cfg():
    try:
        with open(CFG, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit("Missing %s with {\"code\": \"<sync code>\"} (the 同步碼 from the app's settings)." % os.path.normpath(CFG))


def save_cfg(cfg):
    with open(CFG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def id_token(cfg):
    if cfg.get("refresh"):
        st, j = http("POST", "https://securetoken.googleapis.com/v1/token?key=" + API_KEY,
                     {"grant_type": "refresh_token", "refresh_token": cfg["refresh"]}, form=True)
        if st == 200 and j.get("id_token"):
            if j.get("refresh_token"):
                cfg["refresh"] = j["refresh_token"]
                save_cfg(cfg)
            return j["id_token"]
    st, j = http("POST", "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + API_KEY, {"returnSecureToken": True})
    if st != 200:
        sys.exit("Anonymous sign-in failed: %s %s" % (st, j))
    cfg["refresh"] = j["refreshToken"]
    save_cfg(cfg)
    return j["idToken"]


def check(lesson):
    for k in ("id", "date", "title", "src"):
        if not lesson.get(k):
            sys.exit("Lesson is missing '%s'" % k)
    a = lesson.get("article") or {}
    if not a.get("p"):
        sys.exit("Lesson needs article.p (paragraphs)")
    for q in a.get("q", []) + (lesson.get("listen") or {}).get("q", []):
        if not (isinstance(q, list) and len(q) >= 3 and isinstance(q[1], list) and 0 <= int(q[2]) < len(q[1])):
            sys.exit("Bad quiz question: %r" % (q,))
    for g in lesson.get("grammar", []):
        if g.get("t") == "mc" and not (isinstance(g.get("o"), list) and 0 <= int(g.get("a", -1)) < len(g["o"]) and "___" in g.get("q", "")):
            sys.exit("Bad grammar mc item: %r" % (g,))
        if g.get("t") == "fix" and not g.get("a"):
            sys.exit("Bad grammar fix item: %r" % (g,))


def push(lessons):
    cfg = load_cfg()
    code = "".join(ch for ch in cfg.get("code", "").upper() if ch.isalnum())
    if len(code) < 20:
        sys.exit("The sync code in %s looks incomplete." % os.path.normpath(CFG))
    url = "https://firestore.googleapis.com/v1/projects/%s/databases/(default)/documents/englishLab/%s/parts/custom" % (PROJECT, code)
    for attempt in range(5):
        tok = id_token(cfg)
        st, doc = http("GET", url, token=tok)
        if st == 404:
            custom, pre = {"items": [], "articles": [], "del": {}, "lessons": []}, "currentDocument.exists=false"
        elif st == 200:
            custom = json.loads(doc["fields"]["j"]["stringValue"])
            pre = "currentDocument.updateTime=" + urllib.parse.quote(doc["updateTime"])
        else:
            sys.exit("Read failed: %s %s" % (st, doc))
        have = {l.get("id"): l for l in custom.get("lessons", [])}
        for l in lessons:
            have[l["id"]] = l
        custom["lessons"] = sorted(have.values(), key=lambda l: (l.get("date", ""), l.get("id", "")))[-KEEP:]
        body = {"fields": {"j": {"stringValue": json.dumps(custom, ensure_ascii=False)},
                           "t": {"integerValue": str(int(time.time() * 1000))},
                           "dev": {"stringValue": "scheduler"}}}
        st, res = http("PATCH", url + "?" + pre, body, token=tok)
        if st == 200:
            print("Uploaded %d lesson(s): %s" % (len(lessons), ", ".join(l["id"] for l in lessons)))
            return
        if st in (400, 409) and "FAILED_PRECONDITION" in json.dumps(res):
            time.sleep(2)   # the app wrote the same document meanwhile: read again and merge
            continue
        sys.exit("Write failed: %s %s" % (st, res))
    sys.exit("Gave up after repeated write conflicts.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    lessons = []
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            lesson = json.load(f)
        check(lesson)
        lessons.append(lesson)
    push(lessons)
