# Caption editor (artifact)
https://claude.ai/artifact/VXcA8tfu85Zg9xwHRz4ssZ  (private to the owner)
- db collection `projects/<id>`: {title, video (/_blob/<asset id>), status 'editing'|'ready', createdAt, updatedAt, lines:[{s,e,t,o}]}
  s/e = seconds in the rendered video, t = current text, o = original transcript text. Empty t = drop the caption.
- Workflow: transcribe -> upload a small proxy (asset) -> set projects/<id> -> client edits & saves / marks 'ready'
  -> read with ArtifactData get -> re-render with the corrected lines.
- Seeded: rally-reel1 (RZ rally reel 1, 57 lines).
