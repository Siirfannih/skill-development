# R4 decode: download, contact sheet, decode table
Open when R4 starts (`SKILL.md` §8). Only posts in `R3/lolos.csv` are downloaded: the sorted table already chose them, so the download stays small (a 9-slide carousel is about 1.5 MB).

## 1. Download (pc-server, shortlist only)
Both tools run without cookies or login (`SKILL.md` §1). A login wall, redirect or empty result is a blocker (`SKILL.md` §2), not a reason to log in. Neither tool has been run live against Instagram yet: on the first run, check the files open and the slide count matches the post, and record the result in RESULT.md.
- **Carousel (images)**: gallery-dl, not on PATH, call it by absolute path. Zero-padded names keep slide order for the sheet.
  ```
  /home/irfan/.local/opt/gallery-dl/bin/gallery-dl --no-mtime -D <folder>/R4/<shortcode>/ -f '{num:>02}.{extension}' <post-url>
  ```
- **Video or reel**: the conservative downloader from the canvas skill library (yt-dlp with `--no-cookies`, size and disk limits). Input is a text file with one post URL per line. It prints a plan by default; `--execute` downloads; files land in `<workspace>/data/instagram/`.
  ```
  python3 /home/irfan/work/canvas-skill-library-20261102/tooling/instagram.py <folder>/R4/urls.txt --workspace <folder>/R4/ --execute
  ```
- Not on pc-server or a path is missing: record it as a blocker; the post stays in R3 without a decode and is not counted as an idea.

## 2. One contact sheet per post
Look at one image of the whole post, not slide by slide: structure (where the switch from value to sell happens, what changes on the last slides) is only visible side by side. Open a single slide only to read small text.
- **Carousel**: slides in reading order, left to right, top to bottom. `tile=5x2` holds up to 10 slides; use `5x4` up to 20.
  ```
  ffmpeg -loglevel error -pattern_type glob -i '<dir>/*.jpg' \
    -vf "scale=360:450:force_original_aspect_ratio=decrease,pad=360:450:(ow-iw)/2:(oh-ih)/2:color=white,tile=5x2:padding=8:color=white" \
    -frames:v 1 <dir>/sheet.jpg
  ```
- **Video**: one frame every few seconds, at most 20 frames (`fps=1/2.5` covers 50 s; raise the interval for longer videos).
  ```
  ffmpeg -loglevel error -i <video> -vf "fps=1/2.5,scale=360:-2,tile=5x4:padding=8" -frames:v 1 <dir>/sheet.jpg
  ```

## 3. Decode table (`R4/<post>/decode.md`)
| Field | What to write |
|---|---|
| Slide map | `#n · role · text (short) · visual note` for every slide |
| Hook mechanics | promise type (number, contrast, identity), emphasis trick (sticker, colour swap, size) |
| Visual system | palette (hex), headline/body size ratio, layout template, what changes on the final slides |
| Value/sell split | e.g. 7 value : 2 sell; where the switch happens and the bridge sentence used |
| Interaction mechanic | comment keyword, save prompt, DM promise; where it appears (slide, caption, both) |
| Weak spots | what not to copy (e.g. a weak bridge between topic and product) |
When the output is a design brief, take pixel-level layers with `claude/vibedesign/cookbook/BEDAH.md`.
