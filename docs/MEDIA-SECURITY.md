# UniEraX Creator Engine — Media Security & Compliance
**Tagline:** One Video. Endless Possibilities.  
**Phase:** 03 — Production-Oriented Video Processing Engine  

---

## 1. Threat Model & Defenses

Video processing engines handle untrusted binary files from users, making them attractive targets for exploit payloads, zip bombs, command injections, and path traversal attacks. UniEraX Creator Engine enforces defense-in-depth across the ingestion and execution surface:

```mermaid
flowchart LR
    A["Untrusted Upload Stream"] --> B["1. File Extension Whitelist"]
    B --> C["2. File Size Quota Check"]
    C --> D["3. Magic Bytes Container Verification"]
    D --> E["4. Sanitized UUID Storage on Disk"]
    E --> F["5. Multi-Tenant Authorization Check"]
    F --> G["6. Safe Subprocess Execution (No shell=True)"]
```

---

## 2. Ingestion Defense Layers

### 2.1 File Extension & MIME Whitelisting
Only authorized container formats are accepted:
- Extensions: `.mp4`, `.mov`, `.webm`, `.mkv`
- MIME Types: `video/mp4`, `video/quicktime`, `video/webm`, `video/x-matroska`

### 2.2 Container Magic Bytes Verification
Before handing files to FFprobe or writing to permanent storage, the engine inspects the first 16 bytes of the binary header:
- **MP4 / MOV:** Requires `ftyp` marker at offset 4 (e.g., `ftypisom`, `ftypmp42`, `ftypqt`).
- **WebM / MKV:** Requires EBML header signature `0x1A 0x45 0xDF 0xA3`.

Files with spoofed extensions (e.g., `malware.exe` renamed to `payload.mp4`) are rejected immediately with `400 Bad Request`.

### 2.3 Upload Size Quotas & Memory Protection
- Uploads are streamed in 64 KB chunks rather than read entirely into RAM, preventing memory starvation attacks.
- Hard size limits are enforced on incoming streams (default 500 MB).

---

## 3. Subprocess & OS Execution Safety

1. **Elimination of `shell=True`:**  
   Under no circumstances is FFmpeg invoked via a command shell string. Every parameter is passed as an isolated token in an argument vector (`list[str]`), preventing command injection via crafted filenames or metadata strings.
2. **Path Traversal Protection:**  
   Client-supplied filenames are never used in filesystem paths. Physical files are referenced strictly by UUID. Path operations are validated with `os.path.abspath` and checked to ensure they reside strictly within the workspace directory.
3. **Execution Timeouts:**  
   Probing is capped at 30 seconds; exports are capped at 1800 seconds. Runaway or hanging processes are terminated automatically.

---

## 4. Multi-Tenant Authorization & Rights Affirmation

1. **Workspace Boundary Scoping:**  
   Every video retrieval, stream, trim, reframe, or export request is verified against the authenticated user's workspace membership. Users cannot access media assets belonging to other workspaces.
2. **Copyright & Rights Affirmation:**  
   The frontend upload modal (`VideoUploadModal.jsx`) requires users to explicitly affirm ownership or licensing of uploaded media before uploading, satisfying DMCA and intellectual property compliance requirements.
