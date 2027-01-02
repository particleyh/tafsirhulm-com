"""Use the app on an emulator the way a person would, and fail if it crashes."""
import re, subprocess, sys, time, glob, os
import xml.etree.ElementTree as ET

PKG = "com.tafsirhulm"
NEED_SERVER = os.environ.get("NEED_SERVER") == "1"
os.makedirs("screens", exist_ok=True)


def adb(*a, timeout=60):
    try:
        r = subprocess.run(["adb", *a], capture_output=True, timeout=timeout)
        return r.stdout.decode("utf8", "ignore")
    except subprocess.TimeoutExpired:
        return ""


def shot(name):
    with open(f"screens/{name}.png", "wb") as f:
        subprocess.run(["adb", "exec-out", "screencap", "-p"], stdout=f, timeout=60)


def check_alive(where):
    log = adb("logcat", "-d", "-b", "crash")
    if PKG in log:
        shot("crash")
        print(log[:5000])
        sys.exit(f"CRASHED: {where}")
    if not adb("shell", "pidof", PKG).strip():
        shot("closed")
        sys.exit(f"APP CLOSED: {where}")
    print("ok:", where, flush=True)


def nodes():
    adb("shell", "rm", "-f", "/sdcard/ui.xml")
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    try:
        return list(ET.fromstring(adb("shell", "cat", "/sdcard/ui.xml")).iter("node"))
    except ET.ParseError:
        return []


def find(*texts, cls=None, wait=30):
    end = time.time() + wait
    while time.time() < end:
        for n in nodes():
            # A "not responding" box from the emulator itself covers the app.
            if n.get("resource-id") == "android:id/aerr_wait":
                tap(n)
                break
            if n.get("package") != PKG:
                continue
            if cls and cls in n.get("class", ""):
                return n
            if any(t in n.get("text", "") for t in texts):
                return n
        time.sleep(1)
    return None


def tap(n):
    x1, y1, x2, y2 = map(int, re.findall(r"\d+", n.get("bounds")))
    adb("shell", "input", "tap", str((x1 + x2) // 2), str((y1 + y2) // 2))


def must(n, what):
    if n is None:
        shot("missing")
        check_alive(what)
        sys.exit(f"NOT FOUND: {what}")
    return n


print(adb("install", "-r", glob.glob("apk/*.apk")[0], timeout=240))
adb("logcat", "-c", "-b", "all")
adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1")
time.sleep(12)
check_alive("opened the app")
must(find("ابدأ التفسير", wait=60), "home screen")
shot("1-home")

def swipe(up):
    a, b = ("1400", "700") if up else ("700", "1400")
    adb("shell", "input", "swipe", "40", a, "40", b, "400")
    time.sleep(1)


swipe(up=True)
tap(must(find("سجل الأحلام"), "history link"))
time.sleep(3)
check_alive("opened the history")
shot("1-history")
adb("shell", "input", "keyevent", "4")
time.sleep(2)
swipe(up=False)

tap(must(find(cls="EditText"), "dream box"))
time.sleep(2)
adb("shell", "input", "text", "I%swas%swalking%son%sa%scalm%ssea")
time.sleep(1)
if "mInputShown=true" in adb("shell", "dumpsys", "input_method"):
    adb("shell", "input", "keyevent", "4")
time.sleep(1)
check_alive("wrote a dream")
tap(must(find("ابدأ التفسير"), "start button"))
time.sleep(2)
check_alive("pressed start")

questions = None
for attempt in range(3):  # emulators lose their connection now and then
    questions = find("تخطي", wait=50)
    if questions is not None:
        break
    shot(f"2-no-questions-{attempt + 1}")
    check_alive("no questions yet")
    n = find("ابدأ التفسير", wait=5)
    if n is not None:
        tap(n)
if questions is None:
    sys.exit("SERVER: no questions" if NEED_SERVER else 0)
shot("2-questions")
for i in range(8):
    n = find("تخطي", wait=6)
    if n is None:
        break
    tap(n)
    time.sleep(1)
    check_alive(f"answered question {i + 1}")

end = time.time() + 180
result = None
ad_since = None
while time.time() < end and result is None:
    result = find("تفسير حلمك", wait=3)
    check_alive("waiting for the answer")
    if "AdActivity" in adb("shell", "dumpsys activity activities | grep -i resumed"):
        # The test ad can be closed after about half a minute.
        ad_since = ad_since or time.time()
        if time.time() - ad_since > 35:
            shot("3-ad")
            adb("shell", "input", "keyevent", "4")
            ad_since = time.time() - 25
    elif result is None:
        retry = find("عرض التفسير", wait=1)
        if retry is not None:
            tap(retry)
shot("3-result")
check_alive("waited for the answer")
if result is None and NEED_SERVER:
    sys.exit("SERVER: no answer")
print("ALL GOOD")
