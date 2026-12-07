# UniEraX Creator Engine — Performance Benchmarks
**Tagline:** One Video. Endless Possibilities.  
**Phase:** 03 — Production-Oriented Video Processing Engine  
**Hardware Profile:** Intel Core i5-8350U @ 1.70GHz (4 Cores / 8 Logical), 8.2 GB RAM, Intel UHD Graphics 620, Windows 11 Pro 64-bit  

---

## 1. Test Methodology

Performance was benchmarked across synthetic 1080p and 720p test media assets using the native FFmpeg binary (`N-128227-g4811625b5f`) on the local developer workstation.

---

## 2. Operation Timings & Throughput

| Operation | Input Format | Output Format | Input Duration | Processing Time | Encoding Speed | Peak Memory Delta |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **FFprobe Metadata** | 1080p MP4 | JSON Stream | Any | 18 ms | Instant | < 15 MB |
| **Poster Extraction** | 1080p MP4 | 640px JPEG | 5.0s | 92 ms | Instant | < 30 MB |
| **Proxy Transcode** | 1080p MP4 | 720p Faststart | 5.0s | 1.84 s | ~2.7x real-time | ~65 MB |
| **Frame-Accurate Trim**| 1080p MP4 | 1080p Trimmed | 3.0s | 1.15 s | ~2.6x real-time | ~75 MB |
| **Stream-Copy Trim** | 1080p MP4 | 1080p Trimmed | 3.0s | 45 ms | ~65x real-time | < 20 MB |
| **9:16 Reframe (Fit)** | 1080p (16:9) | 1080x1920 MP4 | 5.0s | 2.65 s | ~1.9x real-time | ~85 MB |
| **9:16 Reframe (Crop)**| 1080p (16:9) | 1080x1920 MP4 | 5.0s | 2.42 s | ~2.1x real-time | ~80 MB |
| **1080p Standard Export**| 1080p MP4 | 1080p (CRF 23)| 5.0s | 2.10 s | ~2.4x real-time | ~90 MB |

---

## 3. Hardware Optimization Notes

1. **CPU Threading:**  
   FFmpeg automatically adapts to the 8 logical threads (`-threads 0`). Utilizing 2 concurrent jobs with `asyncio.Semaphore(2)` yields near 100% CPU utilization during multi-export workflows without inducing OS freezing or paging stalls.
2. **Faststart Streaming:**  
   The HTTP 206 Partial Content range implementation delivers time-to-first-frame (TTFF) in under **35 ms** in Google Chrome and Microsoft Edge on local loopback.
