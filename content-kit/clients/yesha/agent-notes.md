# Yesha agent — durable notes & Moshe's preferences

- Branch: claude/yesha-content-agent. Outputs: content-kit/yesha/agent/YYYY-MM-DD-HHMM-<slug>/ (make.py + post.jpg + caption.md).
- israelhayom.co.il blocks automated reading (403); use JPost / inn / srugim / ynet to verify.
- Archive photos usable: yesha/2026-12-project-chanukah/build/*.jpg (low-res video frames, 576x1024; ok for posts with slanted panels, not full-bleed sharp).
- (No feedback from Moshe yet.)

## Fixed design system (Moshe 2026-12-28: "עיצוב קבוע, ברמת אפטר אפקטס הכי גבוהה")
- ALWAYS build posts with content-kit/yesha/agent/kit/yesha_kit.py ("Signature" system). Don't go back to flat templates.
- Fixed frame on every post: corner crop-marks, white logo top-right, glass kicker chip with LB dot top-left,
  signature footer bar (hairline + LB tick, "מועצת יש״ע | יהודה ושומרון" right, source/photo credit left), film grain.
- Two variants: TYPE (bg_type: deep navy + glow + topographic contour lines) for news without a photo;
  PHOTO (grade_photo + navy gradients + faint contours) for photo posts.
- Headline = headline3d (gradient face, BLUE→DEEP extrusion, cast shadow). Body text in glass cards / blue shards with an LB edge strip.
- Avoid the ghost outline word over busy areas (reads as stray lines) — not used for now.
- Variety stays inside the system: change layout of the middle zone (cards, list, big number, quote, split photo) each post.
- Moshe 2026-12-28: country flags are welcome when a post lists countries (kit.waving_flag: cloth wave + shading). Flags are the one allowed exception to the palette.
- Moshe 2026-12-28: headlines should state the action plainly ("מגיבה לחרם ... ומטילה סנקציות על המדינות הבאות"), not only a label.
- Moshe 2026-12-28: NO corner crop-marks (frame_marks) — he dislikes the lines at the edges. Don't use them.
- Moshe 2026-12-28: kit look alone is still "too generic". Each post needs its own visual idea/composition
  (e.g. Florida v4 = map infographic: glowing Florida outline + light arcs to waving flags). Concept first, template second.
- 2026-12-28: sent 4 template directions (agent/templates-2026-12-28: big-number+bars, verse over photo, diagonal split update, condolence). Waiting for Moshe's pick.
- Moshe 2026-12-28: headline should be a full sentence, not one oversized keyword (Florida v6). Map/lens concept approved as direction.
- Moshe 2026-12-28: no 'מהעולם'-style kicker chip on the final Florida post. Use kicker chips only when they add info.
- Moshe 2026-12-29 sent own footage (Judean Desert winter). Reels from his clips: silent track, he adds music in Instagram. Avoid clips with identifiable faces (IMG_4246 selfie at ~10s skipped).
- Short footage reels ("תיעוד"): council look per Moshe ref (הפגנת חירום reel): full-width BLUE stripe ~0.86 opacity in lower third (y 1300-1500 of 1920), 2 centred white flat lines; white box tag with BLUE text sitting on top of the stripe. No blur, no 3D text. Logo top-right.
- IMPORTANT: when Moshe says "סטרייפ" / "הפס הכחול" he means exactly this design (council reel look above): full-width blue stripe + white centred text + white tag box. Default for all footage reels.
- Calendar: Hebrew Language Day = כ״א בטבת (Ben-Yehuda's birthday). Moshe wants creative takes on such days; check Hebrew calendar each run for special days.
- Moshe 31.12: dictionary-style carousel was 'boring and simple'. Wants bolder visual concepts (e.g. typographic map made of names). Prefer one striking visual idea over plain text layouts.
- Geo accuracy: for any map with place names use real coordinates. J&S community coords (Wikidata CC0) saved at content-kit/yesha/agent/2026-12-31-1400-hebrew-day-name-map/settlements_wikidata.json - reuse.
- Moshe 31.12: even on Hebrew Day keep headlines in SIMPLE everyday Hebrew. Short, plain, connected to the visual (e.g. 'המפה מדברת עברית').
- Isaiah 35:1 desert verse used 31.12 (arch layout, donkey frame). IMG_4229 shows lined reservoirs, NOT rain pools - don't caption as rain. IMG_4151 has a village on the horizon.
- AI illustration (Higgsfield) of IAF-style jets over J&S hills used as story background 2.1.2027 - marked 'תמונת אילוסטרציה'. Moshe liked more dramatic imagery over plain graphics.
