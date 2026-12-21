# Video Capability Audit

**Project:** PornGuard AI
**Sprint:** 30
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Summary

Video inspection is partially implemented. The content script scans video posters (once per poster URL) and samples video frames at throttled intervals. Both paths feed into the same local AI inference engine used for images. Cross-origin frame capture is counted as unavailable, not as clean. Video scanning is NOT reported as available in the capability status dashboard because the offscreen engine does not advertise videoCapabilities (conservative design).

## 2. What is implemented

### 2.1 Video poster scanning

- File: extension/content.js, function scanPoster(video, generation)
- Triggered when a video element with a poster attribute is encountered during the page sweep (scanGeneration check).
- Deduplicates by poster URL (seenPosters set, bounded at MAX_POSTERS).
- Calls sharedClassify(poster) which routes to the offscreen classifyBytes path.
- On explicit/suggestive verdict: applies blur and stops further frame sampling for that video (stopVideo).
- On unavailable result: marks AI unavailable, stops video.
- On invalid verdict: notes failure, continues.
- Counted in activity as videoFramesScanned / videoFramesFlagged.

### 2.2 Video frame sampling

- File: extension/content.js, function startVideoSamples(video, generation)
- Throttled: samples at approximately 2.5 second intervals (samples counter, inFlight guard).
- Captures a frame from the playing video via canvas drawImage.
- Cross-origin videos: capture fails, counted as unavailableCaptures (not as scanned or clean).
- Same-origin videos: frame is classified; counted as videoFramesScanned.
- Per-video telemetry tracked (framesSent, framesCompleted, failures, unusableCaptures, pausedTicks, frameTimes).
- Bounded workload list (max 120 video records).

### 2.3 Activity and diagnostics

- activity.js tracks videoFramesScanned and videoFramesFlagged separately from imagesScanned.
- Successful scan rate computed over images + video frames combined.
- Diagnostics export includes videoFramesScanned and videoFramesFlagged.
- Dashboard shows "Video frames scanned: N (M flagged)".

## 3. What is NOT implemented

- No bounding-box or region-based video analysis (model returns regions but they are not used for video).
- No audio analysis.
- No continuous (every-frame) processing (deliberately avoided for resource control).
- No video-specific model or preprocessing (frames are treated as images).
- No frame deduplication beyond poster dedup.
- No adaptive sampling rate based on video content changes.

## 4. Throttling and resource control

- Frame sampling interval: ~2.5 seconds per video.
- Max concurrent videos tracked: 120 (workload.videos bounded).
- inFlight guard prevents overlapping capture/classify calls on the same video.
- pausedTicks counts frames skipped while paused.
- Queue (max 8) bounds concurrent inference across all media.
- Offscreen page closes after 5 minutes idle to release memory.

## 5. Cross-origin handling

- Same-origin video frames: captured and scanned. Counted as videoFramesScanned.
- Cross-origin video frames: capture throws, counted as unavailableCaptures. Never counted as scanned or clean. Verified in AI acceptance test ("cross-origin video capture is counted as unavailable").
- This is a security/privacy boundary: cross-origin pixel data is not extracted.

## 6. Changing video content

- Poster scanning is triggered per unique poster URL. If the poster changes, the new poster is scanned.
- Frame sampling captures the current frame at each interval, so changing content is sampled over time.
- No explicit scene-change detection; sampling is time-based only.

## 7. Capability reporting inconsistency

- ai_status.js reports videoPosterScanning and videoFrameSampling as unavailable when the model is ready, because the offscreen engine does not report videoCapabilities (engine.videoCapabilities is undefined).
- The diagnostics report (diagnostics.js) shows the same capabilities (derived from describeAiStatus), so it also shows them as false.
- However, the AI acceptance test diagnostic JSON showed videoPosterScanning: True and videoFrameSampling: True in one run. This discrepancy needs investigation; it may be a test fixture difference.
- The unit test (activity_ai_status_test.mjs) explicitly expects video capabilities to be false when ready ("video capabilities not overclaimed").
- Content.js clearly implements video scanning. So the capability status under-reports a working feature.

This is a reporting defect, not a missing capability. Recommendation: either (a) have the offscreen engine report videoCapabilities: {poster: true, frameSampling: true} when the model is ready, or (b) derive video capabilities from aiImages in ai_status.js. Option (a) is more precise. Either change requires updating the "not overclaimed" unit test expectation.

## 8. Performance measurements (video)

- No dedicated video benchmark was run in this sprint.
- Video frame inference uses the same model and path as image inference (warm median ~100-200 ms).
- Per-frame millisecond timings are not captured by the harness; only counts are recorded in activity.
- The ai_memory_performance_report.json notes: "edge_same_origin_video_frames_scanned is a count of frames, not milliseconds."

## 9. Failure modes

- Cross-origin capture: counted as unavailableCaptures, not scanned/clean.
- AI unavailable: stops all video timers, no new frame sampling, reports unavailable.
- Timed-out inference: provider stalled, further inference refused.
- Invalid frame: noteFailure, continues to next sample.

## 10. Conclusion

Video inspection is genuinely implemented for both posters and frames, with throttling, cross-origin safety, and activity counting. It is not continuously processed (resource-controlled). The main gap is capability reporting (under-reports working feature) and the absence of dedicated video performance benchmarks. No video-specific model or accuracy evaluation exists. Accuracy remains NOT MEASURED for all media types.