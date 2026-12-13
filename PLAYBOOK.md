# Temple Trail daily reel playbook

Account: @the.temple.trail (Windsor connector `instagram`, account id 17841428632596362)
Plan + results sheet: https://claude.ai/artifact/JaNg171HX3GoLW659anX2u

## Setup in a fresh session (paths are hardcoded, keep them)
1. `pip install --break-system-packages -q torch --index-url https://download.pytorch.org/whl/cpu`
   then `pip install --break-system-packages -q transformers soundfile cairocffi fonttools loguru espeakng-loader phonemizer-fork num2words addict librosa`
   then `pip install --break-system-packages -q --ignore-requires-python --no-deps kokoro==0.9.4 misaki==0.9.4`
   (Python 3.13: vo.py stubs `spacy`, which Hindi does not need.)
2. `mkdir -p /home/claude/fonts && cp pipeline/fonts/*.ttf /home/claude/fonts/`
3. `mkdir -p /home/claude/reel && cp pipeline/illustration_lib.py /home/claude/reel/render.py`

## Per reel
1. Pick the day's temple + hook from the sheet. Research facts on the web, 2+ sources per claim. Legends are said as legends (लोककथा / कहा जाता है). Popular viral claims go in myth-buster form.
2. Write lines.json (7 lines, ~35-40s total, line 0 = hook with curiosity question, last line = comment/share CTA). Each line is a list of "parts" with an acting direction, like a storyteller: `{"t": text, "s": style, "p": pause_after}`; styles = normal | surprise | excited | slow | whisper. Rules: whisper the secret/mystery half-lines, "surprise" on the shocking fact (with "!"), "slow" on the big reveal, 0.3-0.6s pause before a reveal, never two whispers in a row. See pipeline/lines_kailasa_example.json. Voice: `python3 vo2.py <dir>/lines.json hm_omega` (writes vo_N.wav into <dir> and fills "t" for captions). Check it with whisper-small ASR (transformers pipeline, language hi) and rewrite any line that comes back garbled.
3. Photos (only for the 1 "real photo proof" moment): `python3 -I wm2.py "<temple name>" <dir> 12` (Wikimedia Commons; credit photographer + licence in caption).
4. Animation: use pipeline/engine.py (shared engine: easing, text, captions, transitions iris/push/pushup/zoom/flash/glitch/wipe, photo card, audio mix, build()). Copy it to /home/claude/today/engine.py and write a reel script like pipeline/examples/r*_reel.py (WORK dir with lines.json + vo_N.wav, one scene function per line, its own palette/THEME). `python3 reel.py stills` renders a contact sheet to check; `python3 reel.py` renders. Older single-file reference: copy anim_kailasa_example.py, keep the engine (easing, transitions, captions, text helpers, render_all) and write NEW scene functions for this temple (one per line). Animation-first, motion every frame, pops/bounces, one real photo card. The Devanagari font has no punctuation/digits glyphs: write numbers in words or with the Latin font, strip punctuation from Hindi text.
5. Render stills first, look at them, fix, then full render. Audio: audio_mix.py (point VO at the work dir). The example anim script reads VO/OUT paths at the top: set both to your work dir.
6. Push mp4 to reels/NNN-<slug>.mp4, URL = https://cdn.jsdelivr.net/gh/bhawraninayan/temple-trail@main/reels/<file> (check 200 + video/mp4).
7. Post with Windsor `create_video_post`, `is_ai_generated: true`, caption in Hindi + short English, CTA, credits, 8-10 hashtags.
8. Update the sheet row (Status = Posted).

## Never
- Never store or use the account password. Never commit secrets.
- Never post a claim you could not verify.
