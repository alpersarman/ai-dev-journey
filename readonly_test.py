import sqlite3
db = sqlite3.connect("file:kargo.db?mode=ro", uri=True)
db.execute("DELETE FROM gonderiler WHERE durum = 'IADE'")