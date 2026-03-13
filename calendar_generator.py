import os
import json
import uuid
from datetime import datetime, timedelta

# Konfigurasi nama fail
JSON_FILE = "Almanak_Falak_2026.json"
ICS_FILE = "Almanak_Falak_2026.ics"


def escape_ics_text(text):
    """Melindungi (escape) aksara khas untuk format ICS."""
    return text.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')


def main():
    if not os.path.exists(JSON_FILE):
        print(f"❌ Ralat: Fail '{JSON_FILE}' tidak dijumpai.")
        print("Pastikan anda menyimpan data di dalam fail JSON yang betul pada folder yang sama.")
        return

    print(f"Membaca fail '{JSON_FILE}'...")
    with open(JSON_FILE, 'r', encoding='utf-8') as f:
        try:
            events = json.load(f)
        except json.JSONDecodeError as e:
            print(f"❌ Ralat format JSON: {e}")
            return

    if not events:
        print("Tiada acara dijumpai untuk diekstrak.")
        return

    print(f"✅ Berjaya mengekstrak {len(events)} acara astronomi.")

    # Menjana format fail ICS (Google Calendar sedia)
    print("Menjana fail kalendar (.ics)...")

    # Masa penjanaan dalam format UTC
    now_utc_str = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

    ics_lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Almanak Falak Malaysia 2026//MY",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:🌌 Falak Malaysia 2026",
        "X-WR-TIMEZONE:Asia/Kuala_Lumpur",
        "X-WR-CALDESC:Jadual fenomena falak dan astronomi bagi tahun 2026 waktu Malaysia."
    ]

    for ev in events:
        # Parse tarikh/masa terus dari format ISO (YYYY-MM-DDTHH:MM:SS)
        start_dt = datetime.fromisoformat(ev['start'])
        end_dt = datetime.fromisoformat(ev['end'])

        # Tukar waktu Malaysia (UTC+8) kepada waktu UTC yang standard untuk ICS
        start_dt_utc = start_dt - timedelta(hours=8)
        end_dt_utc = end_dt - timedelta(hours=8)

        dtstart = start_dt_utc.strftime("%Y%m%dT%H%M%SZ")
        dtend = end_dt_utc.strftime("%Y%m%dT%H%M%SZ")

        # Jana UID unik supaya acara tidak bertindih jika diimport berulang kali
        uid = f"{dtstart}-{uuid.uuid4().hex[:8]}@falak2026.my"

        summary = escape_ics_text(ev['title'])
        description = escape_ics_text(ev['description'])

        ics_lines.extend([
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{now_utc_str}",
            f"DTSTART:{dtstart}",
            f"DTEND:{dtend}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{description}",
            "END:VEVENT"
        ])

    ics_lines.append("END:VCALENDAR")

    # Tulis output ke dalam fail ICS
    with open(ICS_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(ics_lines))

    print(f"🎉 Selesai! Fail '{ICS_FILE}' telah berjaya dicipta.")
    print(
        "Anda kini boleh memuat naik fail ini ke Google Calendar melalui: Tetapan (Settings) -> Import & Ekstrak (Import & export) -> Pilih fail ini.")


if __name__ == "__main__":
    main()