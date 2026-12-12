#!/usr/bin/env python3
"""Prüft jeden Eintrag in kanallar.json.

- stream:   HLS-Adresse muss antworten und mit #EXTM3U beginnen
- youtube:  der offizielle Kanal muss gerade live sein
- playlist: die YouTube-Liste muss noch existieren
- tv/files: jede Sendung der eigenen Sender (Datei oder YouTube-Video) wird einzeln geprüft

Fällt ein Eintrag zwei Prüfungen hintereinander aus, bekommt er "off": true
und die App blendet ihn aus. Läuft er wieder, wird "off" entfernt.
Einträge mit "check": false werden nur gemeldet, nie ausgeblendet
(z. B. Sender, die nur aus Europa erreichbar sind).
"""
import json, sys, urllib.request, urllib.parse, datetime

UA = "Mozilla/5.0 (Linux; Android 9; AFTSSS) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
HDR = {"User-Agent": UA, "Accept-Language": "tr,de;q=0.8", "Cookie": "CONSENT=YES+1; SOCS=CAI"}

def get(url, limit=3000000):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, r.read(limit).decode("utf-8", "ignore")

def check(ch):
    t = ch.get("type")
    try:
        if t == "stream":
            s, body = get(ch["url"], 20000)
            return s == 200 and "#EXTM3U" in body, f"HTTP {s}"
        if t == "youtube":
            s, body = get("https://www.youtube.com/channel/" + ch["channel"] + "/live")
            live = '"isLiveNow":true' in body or '"isLive":true' in body
            return live, "live" if live else "nicht live"
        if t == "playlist":
            u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
                "https://www.youtube.com/playlist?list=" + ch["list"], safe="")
            s, _ = get(u, 5000)
            return s == 200, f"HTTP {s}"
        if t in ("tv", "files"):
            return True, "Sendeplan (Sendungen werden einzeln geprüft)"
        return True, "nicht prüfbar"
    except Exception as e:
        return False, type(e).__name__ + ": " + str(e)[:80]

def item_ok(it):
    """Eine Sendung eines eigenen Senders: Datei muss antworten, YouTube-Video muss einbettbar sein."""
    try:
        if it.get("src"):
            req = urllib.request.Request(it["src"], headers=dict(HDR, Range="bytes=0-1023"))
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status in (200, 206)
        if it.get("yt"):
            u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
                "https://www.youtube.com/watch?v=" + it["yt"], safe="")
            s, _ = get(u, 5000)
            return s == 200
    except Exception:
        return False
    return True

def check_programs(data, status):
    """Prüft alle Sendungen der eigenen Sender (Haci …). Kaputte Sendungen bekommen nach
    zwei Fehlschlägen "off": true, die App lässt sie im Sendeplan aus."""
    import time
    seen, changed, report = {}, False, []
    progs = data.get("programs", {})
    items = [it for prog in progs.values() for it in prog]
    keys = []
    for it in items:
        k = it.get("yt") or it.get("src")
        if k and k not in seen:
            seen[k] = None; keys.append((k, it))
    for k, it in keys:
        seen[k] = item_ok(it); time.sleep(0.2)
    bad = [k for k, ok in seen.items() if not ok]
    print(f"Sendungen geprüft: {len(seen)}, nicht erreichbar: {len(bad)}")
    if seen and len(bad) > 0.3 * len(seen):
        report.append(f"Sendungen: {len(bad)} von {len(seen)} nicht erreichbar – vermutlich Störung bei der Prüfung, nichts ausgeblendet.")
        return False, report
    pst = status.setdefault("_sendungen", {})
    for k, ok in seen.items():
        pst[k] = 0 if ok else pst.get(k, 0) + 1
    for it in items:
        k = it.get("yt") or it.get("src")
        if not k: continue
        if pst.get(k, 0) >= 2 and not it.get("off"):
            it["off"] = True; changed = True; report.append("Sendung ausgeblendet: " + it.get("t", k))
        elif pst.get(k, 0) == 0 and it.get("off"):
            it.pop("off"); changed = True; report.append("Sendung wieder da: " + it.get("t", k))
    return changed, report

def main():
    data = json.load(open("kanallar.json", encoding="utf-8"))
    try: status = json.load(open("status.json", encoding="utf-8"))
    except Exception: status = {}
    hidden, back, broken = [], [], []
    for ch in data["channels"]:
        name = ch["name"]
        ok, info = check(ch)
        st = status.get(name, {"fails": 0})
        st["fails"] = 0 if ok else st.get("fails", 0) + 1
        st["last"] = info
        status[name] = st
        print(("OK    " if ok else "FEHLT ") + name + "  (" + info + ")")
        if not ok: broken.append(f"{name} ({info})")
        if ch.get("check") is False: continue
        if st["fails"] >= 2 and not ch.get("off"):
            ch["off"] = True; hidden.append(name)
        elif ok and ch.get("off"):
            ch.pop("off"); back.append(name)
    pchanged, preport = check_programs(data, status)
    if hidden or back or pchanged:
        data["version"] = int(datetime.datetime.utcnow().strftime("%Y%m%d%H%M"))
        data["updated"] = datetime.date.today().isoformat()
        json.dump(data, open("kanallar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(status, open("status.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    lines = []
    if hidden: lines.append("**Ausgeblendet** (zweimal hintereinander nicht erreichbar): " + ", ".join(hidden))
    if back: lines.append("**Wieder da**: " + ", ".join(back))
    if broken: lines.append("Heute nicht erreichbar: " + ", ".join(broken))
    lines += preport
    open("bericht.md", "w", encoding="utf-8").write("\n\n".join(lines))
    print(f"\n{len(broken)} nicht erreichbar, {len(hidden)} ausgeblendet, {len(back)} wieder da")
    # Nachricht nur, wenn sich in der App etwas ändert
    open("aenderung.txt", "w").write("ja" if (hidden or back or pchanged) else "nein")

if __name__ == "__main__":
    main()
