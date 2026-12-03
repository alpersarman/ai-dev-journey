import os
import random
import sqlite3
from datetime import date, timedelta

if os.path.exists("kargo.db"):
    os.remove("kargo.db")

con = sqlite3.connect("kargo.db")
con.execute("""
    CREATE TABLE gonderiler (
        id INTEGER PRIMARY KEY,
        gonderi_no TEXT,
        musteri TEXT,
        sehir TEXT,
        durum TEXT,
        olusturma_tarihi TEXT,
        teslim_tarihi TEXT,
        ucret REAL
    )
""")

random.seed(7)  # her çalıştırmada aynı veri çıksın
musteriler = ["Aksoy Ticaret", "Demir Market", "Yıldız Tekstil", "Kaya Elektronik"]
sehirler = ["Istanbul", "Ankara", "Izmir", "Bursa", "Antalya"]
durumlar = ["TESLIM_EDILDI", "YOLDA", "SUBEDE_BEKLIYOR", "IADE"]

rows = []
for i in range(1, 41):
    olusturma = date(2026, 11, 1) + timedelta(days=random.randint(0, 28))
    durum = random.choice(durumlar)
    teslim = None
    if durum == "TESLIM_EDILDI":
        teslim = (olusturma + timedelta(days=random.randint(1, 6))).isoformat()
    rows.append((str(10000 + i), random.choice(musteriler), random.choice(sehirler),
                 durum, olusturma.isoformat(), teslim, round(random.uniform(50, 500), 2)))

con.executemany(
    "INSERT INTO gonderiler (gonderi_no, musteri, sehir, durum, olusturma_tarihi, teslim_tarihi, ucret) "
    "VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
con.commit()
con.close()
print("kargo.db oluşturuldu: 40 gönderi")