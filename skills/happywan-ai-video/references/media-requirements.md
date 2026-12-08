# Media requirements

Check a file before uploading it. A file outside these limits is refused before
anything is charged, so the fix costs only time.

| | Pictures | Videos | Sounds |
|---|---|---|---|
| Formats | JPEG, PNG, WebP, BMP, TIFF, GIF | MP4 or MOV, H.264 or H.265 | MP3 or WAV |
| File size | up to 30 MB | up to 50 MB | up to 15 MB |
| Width and height | 240 to 8000 px each | 240 to 4096 px each | — |
| Shape | long side at most 8 times the short side | long side at most 8 times the short side | — |
| Length | — | 2 to 45 seconds, 24 to 60 fps | 2 to 45 seconds |

Reference videos together run 45 seconds at most, and so do reference sounds. On
the edit route that 45 seconds includes the source video.

## Pick the right picture

- **Opening frame:** crop it to the shape the video needs before uploading,
  because the video keeps that shape. A sharp, well-lit picture with room for
  the movement works best.
- **Two frames:** the same shape, and the same person, product, or place in
  both. Very different pictures give a dissolve rather than a movement.
- **A person or product to keep:** two or three clear views beat one, sent as
  references.

## Fix what does not fit

- Too long: trim to the seconds that matter. On routes billed for source
  seconds this also lowers the price.
- Video over 50 MB: trim it, or export again as MP4 (H.264) at a lower bitrate.
- Wrong format: export again as MP4 (H.264), JPEG, or MP3.
- iPhone HEIC photo: convert it to JPEG first.
- Too small: ask for the original. Enlarging a small picture does not add detail.

The bundled client uploads one file at a time and needs the exact type:

```text
python3 scripts/mcp_client.py upload ./clip.mov --mime-type video/quicktime
```

Uploading moves the file. It does not tell you what the file shows or says.
