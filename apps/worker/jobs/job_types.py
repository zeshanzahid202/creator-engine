"""
UniEraX Creator Engine — Background Job Types & Status Constants
"""

class JobType:
    MEDIA_PROBE = "MEDIA_PROBE"
    THUMBNAIL_GENERATION = "THUMBNAIL_GENERATION"
    PROXY_GENERATION = "PROXY_GENERATION"
    VIDEO_TRIM = "VIDEO_TRIM"
    ASPECT_RATIO_CONVERSION = "ASPECT_RATIO_CONVERSION"
    PREVIEW_RENDER = "PREVIEW_RENDER"
    FINAL_EXPORT = "FINAL_EXPORT"
    TRANSCRIPTION = "transcription"
    AI_CLIPPING_PIPELINE = "AI_CLIPPING_PIPELINE"

class JobStatus:
    WAITING = "waiting"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
