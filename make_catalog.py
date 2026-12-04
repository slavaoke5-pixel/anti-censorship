#!/usr/bin/env python3
"""Собирает catalog.json из mp3 в папке tracks/. Запуск: python3 make_catalog.py  (из корня репозитория).

Имя файла задаёт трек:
  25319594.mp3                      — замена звука трека Яндекса с этим id (название берётся из Яндекса)
  6000000123456789 - Исполнитель - Название.mp3  — новый трек (id из 6000000 + 8 цифр, придумайте свободный)
  Исполнитель - Название.mp3        — новый трек, id выдастся сам и запомнится в ids.json
Длительность берётся из тегов, если установлен mutagen (pip install mutagen); иначе не указывается."""
import json, re
from pathlib import Path

root = Path(__file__).parent
tracks_dir = root / "tracks"
ids_path = root / "ids.json"   # запоминает выданные id: у файла он не должен меняться
ids = json.loads(ids_path.read_text("utf-8")) if ids_path.exists() else {}

def duration_ms(p):
    try:
        from mutagen import File
        f = File(p)
        return int(f.info.length * 1000) if f and f.info else 0
    except Exception:
        return 0

def new_id():
    used = {int(v) for v in ids.values()}
    n = 6000000_00000001
    while n in used:
        n += 1
    return str(n)

out = []
for p in sorted(tracks_dir.glob("*.mp3")):
    stem = p.stem
    d = duration_ms(p)
    e = {"file": f"tracks/{p.name}"}
    if re.fullmatch(r"\d{1,20}", stem):
        e["id"] = stem
    else:
        m = re.fullmatch(r"(6000000\d{8}) - (.+?) - (.+)", stem)
        if m:
            e.update(id=m[1], artists=m[2], title=m[3])
        else:
            m = re.fullmatch(r"(.+?) - (.+)", stem)
            if not m:
                print("пропущен (нет «Исполнитель - Название»):", p.name); continue
            e.update(artists=m[1], title=m[2])
            e["id"] = ids.setdefault(stem, new_id())
        e["virtual"] = True
    if d:
        e["durationMs"] = d
    out.append(e)

ids_path.write_text(json.dumps(ids, ensure_ascii=False, indent=1), "utf-8")
(root / "catalog.json").write_text(json.dumps({"tracks": out}, ensure_ascii=False, indent=1), "utf-8")
print(f"catalog.json: {len(out)} треков")
