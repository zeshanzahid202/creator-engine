import sqlite3
import os

db_path = "storage/unierax.db"
if os.path.isfile(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    def get_cols(table):
        c.execute(f"PRAGMA table_info({table})")
        return [row[1] for row in c.fetchall()]

    # 1. Transcripts
    trans_cols = get_cols("transcripts")
    print("Existing transcripts cols:", trans_cols)
    for col, typ in [
        ("media_asset_id", "VARCHAR(36)"),
        ("workspace_id", "VARCHAR(36)"),
        ("status", "VARCHAR(32) DEFAULT 'completed'"),
        ("processing_time_seconds", "FLOAT DEFAULT 0.0")
    ]:
        if col not in trans_cols:
            c.execute(f"ALTER TABLE transcripts ADD COLUMN {col} {typ}")
            print(f"Added {col} to transcripts")

    # 2. Transcript segments
    seg_cols = get_cols("transcript_segments")
    print("Existing transcript_segments cols:", seg_cols)
    for col, typ in [
        ("is_user_edited", "BOOLEAN DEFAULT 0"),
        ("speaker_label", "VARCHAR(64)")
    ]:
        if col not in seg_cols:
            c.execute(f"ALTER TABLE transcript_segments ADD COLUMN {col} {typ}")
            print(f"Added {col} to transcript_segments")

    # 3. Detected scenes
    scene_cols = get_cols("detected_scenes")
    print("Existing detected_scenes cols:", scene_cols)
    for col, typ in [
        ("media_asset_id", "VARCHAR(36)")
    ]:
        if col not in scene_cols:
            c.execute(f"ALTER TABLE detected_scenes ADD COLUMN {col} {typ}")
            print(f"Added {col} to detected_scenes")

    # 4. Clip candidates
    cand_cols = get_cols("clip_candidates")
    print("Existing clip_candidates cols:", cand_cols)
    for col, typ in [
        ("media_asset_id", "VARCHAR(36)"),
        ("workspace_id", "VARCHAR(36)"),
        ("title", "VARCHAR(255)"),
        ("suggested_hashtags", "TEXT DEFAULT '[]'"),
        ("status", "VARCHAR(32) DEFAULT 'pending_review'"),
        ("preview_path", "VARCHAR(1024)"),
        ("preview_job_id", "VARCHAR(36)")
    ]:
        if col not in cand_cols:
            c.execute(f"ALTER TABLE clip_candidates ADD COLUMN {col} {typ}")
            print(f"Added {col} to clip_candidates")

    conn.commit()
    conn.close()
    print("Phase 04 SQLite migration successfully executed!")
else:
    print("storage/unierax.db does not exist yet.")
