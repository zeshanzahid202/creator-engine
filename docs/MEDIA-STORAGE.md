# UniEraX Creator Engine — Media Storage Architecture
**Tagline:** One Video. Endless Possibilities.  
**Phase:** 03 — Production-Oriented Video Processing Engine  

---

## 1. Storage Directory Hierarchy

To guarantee multi-tenant privacy, prevent filename collisions, and eliminate cross-workspace data leakage, all media files are partitioned hierarchically on disk by workspace UUID:

```text
storage/
├── unierax.db                      # Local SQLite database (development mode)
├── uploads/                        # Raw source videos uploaded by users
│   └── {workspace_id}/
│       └── {asset_id}.mp4          # Preserved source file
├── previews/                       # Posters and faststart proxies
│   └── {workspace_id}/
│       ├── {asset_id}_thumb.jpg    # 640px JPEG poster frame
│       └── {asset_id}_proxy.mp4    # 720p H.264 faststart playback proxy
├── exports/                        # Completed render artifacts
│   └── {workspace_id}/
│       └── {export_id}.mp4         # Final exported MP4 file
└── temporary/                      # Intermediate scratch files
    └── {job_id}/
        ├── pass1.log
        └── chunk_001.ts
```

---

## 2. Retention & Lifecycle Rules

1. **Uploads (`storage/uploads/`):**  
   Retained indefinitely until explicitly deleted by an authorized workspace member or when project retention policies expire. Deleting a media asset via `DELETE /api/v1/media/{id}` immediately removes both the database record and associated physical files on disk.
2. **Previews (`storage/previews/`):**  
   Generated deterministically. Can be purged and re-generated on demand using background tasks.
3. **Exports (`storage/exports/`):**  
   Retained according to the tenant's plan quota (e.g., 30 days for Free, 90 days for Pro).
4. **Temporary Scratch (`storage/temporary/`):**  
   Cleaned automatically upon job completion, cancellation, or failure. A periodic cleanup task purges orphaned folders older than 24 hours.

---

## 3. Storage Security & Path Traversal Mitigations

- **No User-Supplied File Paths on Disk:**  
  Raw client filenames (e.g., `../../etc/passwd` or `my movie (1).mp4`) are **never** used as disk paths. Physical files are stored strictly using generated UUIDv4 tokens (`{uuid}.mp4`).
- **Original Filename Preservation:**  
  The user-facing filename is stored exclusively in the `media_assets.file_name` database column for display and export headers (`Content-Disposition: attachment; filename="OriginalName_Export.mp4"`).
- **Workspace Boundary Containment:**  
  Every storage path is resolved and validated with `os.path.commonpath` to guarantee that disk operations remain strictly confined within the configured `MEDIA_STORAGE_ROOT`.
