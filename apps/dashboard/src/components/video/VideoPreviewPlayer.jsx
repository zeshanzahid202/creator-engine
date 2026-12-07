import React, { useState, useRef, useEffect } from "react";
import {
  Play,
  Pause,
  Volume2,
  VolumeX,
  Maximize,
  Minimize,
  RotateCcw,
  RotateCw,
  Settings,
  Sparkles,
  Loader2
} from "lucide-react";

export function VideoPreviewPlayer({
  src,
  poster = null,
  aspectRatio = "16:9",
  onTimeUpdate = null,
  currentTimeExternal = null,
  onLoadedMetadata = null
}) {
  const videoRef = useRef(null);
  const containerRef = useRef(null);

  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [volume, setVolume] = useState(1);
  const [isMuted, setIsMuted] = useState(false);
  const [playbackRate, setPlaybackRate] = useState(1);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [buffering, setBuffering] = useState(false);
  const [showControls, setShowControls] = useState(true);

  // Sync external seek if provided
  useEffect(() => {
    if (
      currentTimeExternal !== null &&
      currentTimeExternal !== undefined &&
      videoRef.current &&
      Math.abs(videoRef.current.currentTime - currentTimeExternal) > 0.5
    ) {
      videoRef.current.currentTime = currentTimeExternal;
    }
  }, [currentTimeExternal]);

  const togglePlay = () => {
    if (!videoRef.current) return;
    if (isPlaying) {
      videoRef.current.pause();
    } else {
      videoRef.current.play().catch(() => {});
    }
  };

  const handleTimeUpdate = () => {
    if (!videoRef.current) return;
    const cur = videoRef.current.currentTime;
    setCurrentTime(cur);
    if (onTimeUpdate) {
      onTimeUpdate(cur);
    }
  };

  const handleLoadedMeta = () => {
    if (!videoRef.current) return;
    const dur = videoRef.current.duration || 0;
    setDuration(dur);
    if (onLoadedMetadata) {
      onLoadedMetadata({
        duration: dur,
        videoWidth: videoRef.current.videoWidth,
        videoHeight: videoRef.current.videoHeight
      });
    }
  };

  const handleSeek = (e) => {
    if (!videoRef.current || duration === 0) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const pos = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    const newTime = pos * duration;
    videoRef.current.currentTime = newTime;
    setCurrentTime(newTime);
  };

  const toggleMute = () => {
    if (!videoRef.current) return;
    const nextMuted = !isMuted;
    videoRef.current.muted = nextMuted;
    setIsMuted(nextMuted);
  };

  const handleVolumeChange = (e) => {
    if (!videoRef.current) return;
    const newVol = parseFloat(e.target.value);
    videoRef.current.volume = newVol;
    setVolume(newVol);
    setIsMuted(newVol === 0);
  };

  const handleSpeedChange = (rate) => {
    if (!videoRef.current) return;
    videoRef.current.playbackRate = rate;
    setPlaybackRate(rate);
  };

  const toggleFullscreen = () => {
    if (!containerRef.current) return;
    if (!document.fullscreenElement) {
      containerRef.current.requestFullscreen().catch(() => {});
      setIsFullscreen(true);
    } else {
      document.exitFullscreen().catch(() => {});
      setIsFullscreen(false);
    }
  };

  const formatTime = (secs) => {
    if (isNaN(secs) || secs < 0) secs = 0;
    const mins = Math.floor(secs / 60);
    const remSecs = Math.floor(secs % 60);
    return `${mins < 10 ? "0" : ""}${mins}:${remSecs < 10 ? "0" : ""}${remSecs}`;
  };

  // Determine aspect ratio class
  const aspectClass =
    aspectRatio === "9:16"
      ? "aspect-[9/16] max-h-[580px]"
      : aspectRatio === "1:1"
      ? "aspect-square max-h-[500px]"
      : aspectRatio === "4:5"
      ? "aspect-[4/5] max-h-[520px]"
      : "aspect-video max-h-[500px]";

  const progressPercent = duration > 0 ? (currentTime / duration) * 100 : 0;

  return (
    <div
      ref={containerRef}
      onMouseEnter={() => setShowControls(true)}
      onMouseLeave={() => isPlaying && setShowControls(false)}
      className="relative flex items-center justify-center bg-black/90 rounded-2xl overflow-hidden shadow-2xl border border-pearl-border dark:border-obsidian-border w-full select-none"
    >
      {/* Video Container with Aspect Ratio framing */}
      <div className={`relative flex items-center justify-center w-full ${aspectClass} overflow-hidden bg-black`}>
        <video
          ref={videoRef}
          src={src}
          poster={poster}
          playsInline
          onPlay={() => setIsPlaying(true)}
          onPause={() => setIsPlaying(false)}
          onTimeUpdate={handleTimeUpdate}
          onLoadedMetadata={handleLoadedMeta}
          onWaiting={() => setBuffering(true)}
          onPlaying={() => setBuffering(false)}
          onClick={togglePlay}
          className="w-full h-full object-contain cursor-pointer"
        />

        {/* Buffering Spinner */}
        {buffering && (
          <div className="absolute inset-0 flex items-center justify-center bg-black/40 pointer-events-none">
            <Loader2 className="w-10 h-10 text-obsidian-accent animate-spin" />
          </div>
        )}

        {/* Big Center Play Button when paused */}
        {!isPlaying && !buffering && (
          <button
            onClick={togglePlay}
            className="absolute p-4 rounded-full bg-obsidian-accent/90 text-obsidian-bg hover:scale-110 transition-transform shadow-xl backdrop-blur-sm"
          >
            <Play className="w-8 h-8 fill-current ml-0.5" />
          </button>
        )}
      </div>

      {/* Custom Bottom Controls Bar */}
      <div
        className={`absolute bottom-0 left-0 right-0 p-3 bg-gradient-to-t from-black/90 via-black/60 to-transparent transition-opacity duration-200 ${
          showControls ? "opacity-100" : "opacity-0 pointer-events-none"
        }`}
      >
        {/* Scrub Bar */}
        <div
          onClick={handleSeek}
          className="relative h-2 w-full bg-white/20 hover:h-2.5 rounded-full cursor-pointer mb-2.5 group transition-all"
        >
          <div
            className="h-full bg-gradient-to-r from-obsidian-accent to-purple-500 rounded-full relative"
            style={{ width: `${progressPercent}%` }}
          >
            <div className="absolute right-0 top-1/2 -translate-y-1/2 w-3.5 h-3.5 bg-white rounded-full shadow-md scale-0 group-hover:scale-100 transition-transform" />
          </div>
        </div>

        {/* Control Buttons & Timings */}
        <div className="flex items-center justify-between text-xs text-white">
          <div className="flex items-center gap-3">
            <button
              onClick={togglePlay}
              className="p-1.5 rounded-lg hover:bg-white/10 transition-colors"
              title={isPlaying ? "Pause (Space)" : "Play (Space)"}
            >
              {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4 fill-current" />}
            </button>

            <button
              onClick={() => {
                if (videoRef.current) videoRef.current.currentTime = Math.max(0, currentTime - 5);
              }}
              className="p-1 hover:text-obsidian-accent"
              title="Rewind 5s"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>

            <button
              onClick={() => {
                if (videoRef.current) videoRef.current.currentTime = Math.min(duration, currentTime + 5);
              }}
              className="p-1 hover:text-obsidian-accent"
              title="Forward 5s"
            >
              <RotateCw className="w-3.5 h-3.5" />
            </button>

            <div className="flex items-center gap-1.5 ml-1">
              <button onClick={toggleMute} className="p-1 hover:text-obsidian-accent">
                {isMuted || volume === 0 ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
              </button>
              <input
                type="range"
                min="0"
                max="1"
                step="0.05"
                value={isMuted ? 0 : volume}
                onChange={handleVolumeChange}
                className="w-16 h-1 bg-white/30 rounded-lg accent-obsidian-accent cursor-pointer"
              />
            </div>

            <span className="font-mono text-[11px] text-zinc-300 ml-2">
              {formatTime(currentTime)} / {formatTime(duration)}
            </span>
          </div>

          <div className="flex items-center gap-2">
            {/* Speed Selector */}
            <div className="flex items-center bg-white/10 rounded-lg p-0.5 text-[10px] font-mono">
              {[1, 1.5, 2].map((s) => (
                <button
                  key={s}
                  onClick={() => handleSpeedChange(s)}
                  className={`px-1.5 py-0.5 rounded ${
                    playbackRate === s ? "bg-obsidian-accent text-obsidian-bg font-bold" : "hover:text-white"
                  }`}
                >
                  {s}x
                </button>
              ))}
            </div>

            <button onClick={toggleFullscreen} className="p-1.5 rounded-lg hover:bg-white/10" title="Fullscreen">
              {isFullscreen ? <Minimize className="w-4 h-4" /> : <Maximize className="w-4 h-4" />}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
