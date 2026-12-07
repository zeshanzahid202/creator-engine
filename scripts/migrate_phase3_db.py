import sqlite3
import os

db_path = "storage/unierax.db"
if os.path.isfile(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    def get_cols(table):
        c.execute(f"PRAGMA table_info({table})")
        return [row[1] for row in c.fetchall()]

    media_cols = get_cols("media_assets")
    print("Existing media_assets cols:", media_cols)
    for col, typ in [
        ("fps", "FLOAT"),
        ("aspect_ratio", "VARCHAR(16)"),
        ("thumbnail_path", "VARCHAR(1024)"),
        ("proxy_path", "VARCHAR(1024)"),
        ("status", "VARCHAR(32) DEFAULT 'ready'")
    ]:
        if col not in media_cols:
            c.execute(f"ALTER TABLE media_assets ADD COLUMN {col} {typ}")
            print(f"Added {col} to media_assets")

    job_cols = get_cols("processing_jobs")
    print("Existing processing_jobs cols:", job_cols)
    for col, typ in [
        ("media_asset_id", "VARCHAR(36)"),
        ("payload_json", "TEXT DEFAULT '{}'"),
        ("result_json", "TEXT DEFAULT '{}'")
    ]:
        if col not in job_cols:
            c.execute(f"ALTER TABLE processing_jobs ADD COLUMN {col} {typ}")
            print(f"Added {col} to processing_jobs")

    conn.commit()
    conn.close()
    print("SQLite migration successfully executed!")
else:
    print("storage/unierax.db does not exist yet. Will be auto-created by engine.")
