Owner-approved narrated film, integrated locally into History Lab.
Populate with tools/history_lab_motion/scripts/bundle-approved-film.mjs.
Run the same script with --check before building to verify approved hashes.
Generated MP4s remain ignored. Text/timing data and the approved poster are tracked.
Owner confirmed ElevenLabs Free-plan generation: non-commercial only; published
titles must include elevenlabs.io or 11.ai. No commercial clearance is implied.
See docs/history_lab/ILOVEYOU_PLATFORM_INTEGRATION.md for the remaining gates.
The two runtime MP4s, captions and manifest are bundled at build time; there are
no runtime ElevenLabs calls. Original/source audio is never bundled in Flutter.
