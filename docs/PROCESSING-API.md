# UniEraX Creator Engine — Processing API Reference
**Tagline:** One Video. Endless Possibilities.  
**Phase:** 03 — Production-Oriented Video Processing Engine  
**Base URL:** `/api/v1`  

---

## 1. Media Assets

### 1.1 Upload Video
- **Endpoint:** `POST /api/v1/media/upload`
- **Content-Type:** `multipart/form-data`
- **Parameters:**
  - `file`: Video binary (`.mp4`, `.mov`, `.webm`, `.mkv`)
  - `workspace_id`: UUID of the destination workspace
  - `project_id` *(optional)*: UUID of an associated project
- **Response (201 Created):**
  ```json
  {
    "id": "e3b0c442-98fc-1c14-9afb-4c7c25d88665",
    "workspace_id": "8f30ad8a-36b1-4c1d-8df6-eb293992b8d1",
    "project_id": null,
    "file_name": "interview_session.mp4",
    "file_size": 25482910,
    "status": "processing",
    "message": "Media uploaded successfully. Probe job queued."
  }
  ```

### 1.2 Get Media Asset
- **Endpoint:** `GET /api/v1/media/{id}`
- **Response (200 OK):**
  ```json
  {
    "id": "e3b0c442-98fc-1c14-9afb-4c7c25d88665",
    "workspace_id": "8f30ad8a-36b1-4c1d-8df6-eb293992b8d1",
    "file_name": "interview_session.mp4",
    "duration_seconds": 124.5,
    "width": 1920,
    "height": 1080,
    "fps": 30.0,
    "aspect_ratio": "16:9",
    "video_codec": "h264",
    "audio_codec": "aac",
    "status": "ready"
  }
  ```

### 1.3 Stream Video (HTTP 206 Partial Content)
- **Endpoint:** `GET /api/v1/media/{id}/stream`
- **Headers:** `Range: bytes=0-1048575`
- **Response (206 Partial Content):**
  - Headers:
    - `Content-Range: bytes 0-1048575/25482910`
    - `Accept-Ranges: bytes`
    - `Content-Type: video/mp4`

### 1.4 Get Poster Thumbnail
- **Endpoint:** `GET /api/v1/media/{id}/thumbnail`
- **Response (200 OK):** Binary image stream (`image/jpeg`).

### 1.5 Trim Video
- **Endpoint:** `POST /api/v1/media/{id}/trim`
- **Payload:**
  ```json
  {
    "start_time": 10.0,
    "end_time": 35.5,
    "reencode": true
  }
  ```
- **Response (202 Accepted):** Returns job object with `job_id`.

### 1.6 Reframe Video
- **Endpoint:** `POST /api/v1/media/{id}/reframe`
- **Payload:**
  ```json
  {
    "target_ratio": "9:16",
    "mode": "fit"
  }
  ```
- **Response (202 Accepted):** Returns job object with `job_id`.

### 1.7 Delete Media Asset
- **Endpoint:** `DELETE /api/v1/media/{id}`
- **Response (200 OK):**
  ```json
  {
    "status": "deleted",
    "id": "e3b0c442-98fc-1c14-9afb-4c7c25d88665"
  }
  ```

---

## 2. Exports & Jobs

### 2.1 Submit Export
- **Endpoint:** `POST /api/v1/exports/`
- **Payload:**
  ```json
  {
    "media_asset_id": "e3b0c442-98fc-1c14-9afb-4c7c25d88665",
    "resolution": "1080p",
    "preset": "standard",
    "aspect_ratio": "9:16"
  }
  ```
- **Response (202 Accepted):** Returns job object.

### 2.2 Download Exported Video
- **Endpoint:** `GET /api/v1/exports/{id}/download`
- **Response (200 OK):** Attachment MP4 binary download.

### 2.3 Live Job Progress SSE Stream
- **Endpoint:** `GET /api/v1/jobs/{id}/stream`
- **Format:** `text/event-stream`
- **Payload:**
  ```json
  data: {"job_id": "...", "status": "running", "progress": 42.5, "fps": 58.2, "speed": "1.9x"}
  ```
