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


## v3 rules (14 Dec 2026, from Nayan's feedback) — these override anything above

### 1. Facts: Wikipedia first
- Before writing a script, read the temple's English Wikipedia article (shell works: `curl -A "TempleTrailReels/1.0" "https://en.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&format=json&redirects=1&titles=<Title>"`).
- Every number and claim in the voice, on-screen text and caption must be in Wikipedia OR in 2 other reliable sources. If Wikipedia says something is tradition/legend ("local oral tradition", "it is said"), say so in Hindi (परंपरा कहती है / लोककथा / कहते हैं). Never write "only one in India", "never", "nobody knows" unless Wikipedia says so.
- Write a `facts.md` next to the reel: each claim -> source sentence/URL. Commit it with the reel.

### 2. Voice: ElevenLabs (connector), not Kokoro
- Use the ElevenLabs connector: creative_generate_speech, model eleven_v4, one call per reel with the WHOLE script; separate lines with `[long pause]`; use tags like [whispers] [surprised] [dramatically] [excited] [slowly] [warmly] [curious] [gasps] [pause].
- Narrators already tested (Hindi): Kaanha DDavU0DewxVhl2DCyu3L (dramatic mythology), Ayush M RQFxpumf4EpUbos0ISTw (thriller/mystery), Daarsh M ZKLMo7Hivg10TWXRJJCi (energetic epic), Anand Bhidu 9nC1whdLrvjfHf0WgaUY (expressive conversational), Ronav M X40UMynwtoQ3QLmPu5dV (gentle storyteller). Rotate; don't reuse the previous reel's narrator.
- Call account_get_usage first. A reel costs ~1000 credits (2 takes). If remaining credits are below the estimate (estimate_only), do NOT fall back to Kokoro: skip the reel and tell Nayan credits ran out.
- After the run: creative_get_flow_run_status once completed -> download media[0].url with curl (elevenlabsusercontent.com is reachable) -> read the `words` timestamps -> line start = first spoken word after each `[long pause]` -> `python3 pipeline/el_cut.py <work> <mp3> <start0,start1,...> <end>` writes vo_N.wav. lines.json "t" = the spoken text of each line without tags.
- Digits in captions are converted to Devanagari digits automatically (engine.clean).

### 3. Watch it as a viewer before posting (mandatory)
Render stills (`python3 reel.py stills`) and LOOK at every frame. Fail and fix if any is true:
- what is on screen does not match what the voice says at that moment (e.g. saying "1444 pillars" while showing abstract sticks -> show a real photo of the pillars instead);
- a big number/claim appears with no visual that makes sense of it;
- any box/tofu glyph, text overlapping text, caption covering the main visual;
- a drawing could be mistaken for the real temple without the word ILLUSTRATION or a real photo nearby;
- the first 2 seconds have no hook text.
Then extract 6 frames from the final mp4 and check again. Use at least one real Wikimedia photo exactly where the most important claim is made.


### 4. Free voice: F5-Hindi cloned from Nayan's own recording (preferred once voice/reference.wav exists)
- Setup: `pip install --break-system-packages -q f5-tts && pip uninstall -y torchcodec --break-system-packages` (pipeline/f5run.py patches torchaudio.load to use soundfile).
- Model: SPRINGLab/F5-Hindi-24KHz (CC-BY-4.0, credit "voice model: SPRING Lab, IIT Madras" in the caption), config F5TTS_Small, CPU, nfe_step 24: ~13x slower than real time (about 7 min per reel).
- Generate one line at a time: `python3 pipeline/f5run.py voice/reference.wav "$(cat voice/reference.txt)" "<line text>" <work>/vo_<i>.wav`. Emotion comes from the reference recording and from punctuation (… ! ?), not tags.
- Check every line with whisper-small ASR (language hi); regenerate any line that comes back garbled.
- Only ever clone voice/reference.wav (Nayan's own voice, recorded for this page). Never clone ElevenLabs or any other person's voice.


## Hashtags (updated 14 Dec 2026)
Instagram caps posts/reels at 5 hashtags (since Dec 2025). Use exactly 5: temple name, place/state, 1 topic tag (e.g. #Kakatiya, #HangingPillar), #IndianTemples, #TempleTrail. Never more.

## Growth rules
No follow/unfollow bots, no bought or bot views, no logging in with the password. Grow with hooks (watch first 3s skip rate), shares-worthy facts, 5 hashtags, YouTube Shorts cross-post, replying to every genuine comment within the hour.

## Reel format rules (from 14 Dec data)
- Kailasa: 1,011 views, 30% skip, ~12.5s avg watch. Konark: 126 views, 47% skip. The first 3 seconds decide reach.
- Length 20-25 s. The temple must be on screen in the first second, with a "wait, what?" question over it.
- Run reels as a numbered series ("Temple #N"). The last line asks viewers to follow for #N+1.
- Every reel is also uploaded as a YouTube Short (queue, 1/day on the free plan).

## Open-source tools in the pipeline (14 Dec)
- faster-whisper (github.com/SYSTRAN/faster-whisper, MIT): engine.py syncs each caption chunk to the spoken word (words_i.json cache, ~5 s per line). On by default; theme sync_words=False turns it off. Install: pip install faster-whisper (pass audio as a numpy array, because the PyAV version here breaks file decoding).
- yt-dlp (github.com/yt-dlp/yt-dlp, Unlicense): pipeline/yt_research.py lists the top temple Shorts by views. Run it in the weekly review and pick topics and hook styles from the winners. Research only; never re-upload anyone's video.
- Not used, by rule: follow/like bots, view boosters, password-login tools (instagrapi etc.).

## Skills + Remotion/Remocn (14 Dec)
- Before writing hooks, captions and hashtags, read skills/instagram-skills/ig-hook-extractor, ig-caption-writer, ig-hashtag-strategist (5 tags max) and skills/marketingskills/social. PLAYBOOK rules win on any conflict (no bots, no follow automation, no password).
- pipeline/remotion is a Remotion project with Remocn components: caption-word-pop (word captions from faster-whisper timings), smash-count (big fact numbers, e.g. 1,444 pillars), hook-punch, up-close (photo detail zoom), drift. Setup: cd pipeline/remotion && npm i && npx remotion browser ensure; render with npx remotion render src/index.ts <Comp> out.mp4 --concurrency=2. Google Fonts are blocked here: components import @/lib/localfont (our Noto Devanagari in public/). Add more with npx shadcn@latest add @remocn/<name>, then repoint any @remotion/google-fonts import to @/lib/localfont.
- Use Remocn scenes for the number reveal and the hook in new reels; keep the Python engine for the rest until a full reel is rendered and checked.

## v4 rules (14 Dec, Nayan): 3 reels a day, Instagram AND YouTube, Remotion style
- 3 reels a day: 09:11, 13:41 and 19:11 IST. Every reel goes to BOTH Instagram and YouTube (Shorts). Never skip YouTube: if Windsor's 1-upload-a-day free limit blocks it, the reel stays in youtube_queue.json and goes up on a later day.
- The Golden Temple langar reel (reels/007, pipeline/remotion/src/Reel6.tsx) is the new standard: Nayan said it is better than everything before. Build new reels the same way: Remotion + Remocn (lumen-count for the big number, caption-word-pop for word captions, drift for photo motion), real Wikimedia photos filling the frame, gold labels, an on-screen question in the first frame, a payoff by second 5, one number per reel, one clear CTA (comment + follow for the next temple), 25-35 s.
- Voice: ElevenLabs eleven_v4 with acting tags ([excited], [whispering], [surprised]), ONE take per reel (generations_count 1) to save credits. Use the word timestamps it returns for captions and scene cuts. Rotate the Hindi narrators.
- ElevenLabs free plan = 10,000 credits a month; one take of a 30 s reel costs about 550. Check account_get_usage first; if under 600 credits are left, don't make the reel: post the next ready reel if any, otherwise tell Nayan the voice credits are out.
- Wikimedia rate-limits our machine: find file names with WebSearch (allowed_domains commons.wikimedia.org), download 1280px thumbs from upload.wikimedia.org one at a time with 20 s gaps, and record author + licence for the caption. Never use a photo whose licence you couldn't confirm without saying so in the caption.
- Hashtags: exactly 5. Captions: hook in the first 125 characters, specific number, one ask.

## Lessons (day 1-2, checked 14 Dec 18:41 IST)
| Reel | Hook type | Views | Avg watch | Skip in 3 s |
|---|---|---|---|---|
| Kailasa (13 Dec) | Mystery question ("2 lakh tonnes… where did it go?") | 1,274 | 11.7 s | 35% |
| Ramappa | Surprising fact / experiment (floating bricks) | 22 (2 h old) | 11.8 s | 35% |
| Konark | Countdown listicle | 159 | 8.4 s | 51% |
| Ranakpur | Quiz ("count the pillars in 3 s") | 28 (5 h old) | 6.9 s | 70% |
| Brihadeeswarar | Myth-buster | too new | | |
- WIN: open on a "wait, what?" fact or mystery question with the temple on screen (Kailasa, Ramappa). They hold ~12 s and lose only a third of viewers in 3 s.
- LOSE: quiz and countdown openers. 50-70% swipe away in 3 s. Don't use them as the opening; a countdown can sit inside a reel, not start it.
- Shares are 0 everywhere: end on a line people want to send (a "did you know your friend doesn't know this" fact), not only "follow".
- Reels posted later the same day got far less reach: spread posts out (09:11 / 13:11 / 19:11), never stack more than 3 a day.
- Tomorrow: Golden Temple (number + question hook) goes first; new reels copy the Kailasa/Ramappa opening.

## Lessons (YouTube research, 15 Dec 2026, pipeline/yt_research.py)
- #1 temple Short by far: Great Big Story, "भारत का स्वर्ण मंदिर प्रतिदिन 100,000 लोगों को भोजन कराता है" (~1.07M views). Same angle as our ready reel 007: post it first.
- Next best are "रहस्य" (mystery) titles about famous temples: Tirupati, Jwalamukhi, Kailasa, Kamakhya, Jagannath. Mystery + famous name beats generic "5 facts" titles (those sit under 100 views).
- Median length of the top Shorts is ~48 s; ours (25-35 s) is fine, keep it.
- Agent Reach was checked and rejected: its Instagram part only reads, needs a logged-in desktop Chrome session (cookies) and risks flags. Never like/follow/comment automatically.

## v5 rules (16 Dec 2026, Nayan: "no reach, too many tokens") — override v4 where they differ
- Data (11 reels): every reel after Kailasa stalls at ~110-135 views (Instagram's first test batch). Avg watch 6.5-12 s on 30-36 s reels, 0 shares, 0 comments. Daily reach fell 942 -> 111 as we went to 3 reels/day.
- New schedule: ONE Thursday-night batch task makes the week's reels (up to 7) into ready_queue.json; a light daily task (19:11 IST) only posts the first ready reel to Instagram + one YouTube upload + comment replies. No rendering or research in the daily task.
- Reels are SHORT: 12-18 s, 25-40 Hindi words, 3-4 scenes, one surprising number, payoff by second 3, ending that loops back to the opening question. Watch-through beats length.
- Post as Trial Reels (trial_params graduation_strategy SS_PERFORMANCE): shown to non-followers first, shared to followers automatically if it performs.
- Voice budget: ElevenLabs free = 10,000 credits/month; a short reel costs ~300. Make only as many reels as credits allow.
- Reuse one composition (src/Short.tsx, JSON per reel) instead of a new .tsx per reel.
- Wikimedia: batch the commons API licence query (many titles in one request); download from thumb.wikimedia.org (1920px) with 30 s gaps. upload.wikimedia.org thumbs return 429.
- Never: follow/like bots, view boosters, password/session-login tools. They risk a ban.

## Lessons (22 Dec 2026, weekly stats, 11 reels, last 14 days)
- 22 Dec, views: Kailasa mystery question 1,284; then Konark countdown 251, Brihadeeswarar myth-buster 176; the other eight sit at 109-135.
- 22 Dec, avg watch: Brihadeeswarar myth 12.4 s, Kailasa 11.7 s, Ranakpur 11.5 s, Ramappa 10.4 s; lowest Golden Temple 6.5 s, Kedarnath 7.0 s. Lowest 3 s skip: Virupaksha 32%, Kailasa 34%.
- 22 Dec, shares: 0 on all 11, comments 0; saves only Kailasa 3, Golden Temple 1. Next batch: mystery question or myth-buster openers.

## Free voice + short-reel pipeline (22 Dec 2026, Nayan: "use free voice whatever you have")
- When ElevenLabs credits are out (next reset 13 Jan 2027), use Chatterbox Multilingual (MIT, Hindi, CPU, ~8x slower than real time), not raw Kokoro. Setup: Python 3.11 venv; torch 2.6 cpu; chatterbox-tts, faster-whisper, kokoro, "setuptools<80". Reference voices are Kokoro's synthetic Hindi voices (first lines of gen.py), never a real person.
- pipeline/short: scripts.json (lines + emotion 0.5-0.8) -> gen1.py (2 takes per line) -> asr.py (separate process, or it runs out of memory; pick the clearest take) -> build.py (audio, captions, scene JSON) -> remotion/stills.mjs stills|render (src/Short.tsx) -> loudnorm.
- LumenCount: Latin suffix only (Hindi matras break).
- Commons: find file names with WebSearch (commons.wikimedia.org only), then one titles query, retrying on 429; the search API is mostly blocked.
- Photos under 1920 px wide: the API's thumburl points at upload.wikimedia.org (always 429). Build the thumb.wikimedia.org URL at 1280 or 960 instead (pipeline/short/dl4.py), 30 s apart.
- Give every photo a unique short code across ALL reels (Kamakhya and Karni Mata once shared "km"), and check each photo is the right temple ("Kashi vishwanath temple.jpg" is the BHU temple).
- Queue filled on 22 Dec 2026 with reels 014-036, one a day to 14 Jan 2027 (Modhera Sun Temple lands on 14 Jan, around Makar Sankranti). ElevenLabs credits return 13 Jan.

## Script rules v6 (29 Dec 2026, Nayan: "improve the script")
Data: 19 reels stall at 110-150 views; 40-56% leave in 3 s; avg watch 5-8 s; 1 share in total. Scripts lost people at "ये है X मंदिर" (s 4-6) and during the spoken "ये उस दोस्त को भेजो" ending.
- 3 lines only, 30-45 Hindi words (12-17 s). Line 1 = the most surprising claim (a contradiction or a famous name + impossible-sounding fact), no "क्या आप जानते हैं". Line 2 = the answer with ONE number. Line 3 = the kicker (best fact held to the end) and, where it fits, words that echo line 1 so the reel loops.
- Never open line 2 with "ये है <temple>". The name goes on screen (label) or inside the sentence.
- Never speak the share CTA. Put "उस दोस्त को भेजो जो..." on screen in the last second and in the caption.
- One number per reel; spoken in Hindi words.
- Only facts already in facts/*.md; legends keep "कथा है / मान्यता है / कहते हैं".
- Rewritten queue: pipeline/short/scripts_v2.json (reels 020-036).
- After pushing a NEW reel file, if https://cdn.jsdelivr.net/gh/bhawraninayan/temple-trail@main/<path> gives 404, purge it: curl https://purge.jsdelivr.net/gh/bhawraninayan/temple-trail@main/<path>, then check again for 200 video/mp4.
- Chatterbox stutters on "छ" clusters (छत्र, छतरी): reword (e.g. "सोना चढ़ाया") and keep the detail in the caption. Re-check every take with ASR; regenerate any line under 0.9.

## Script rules v7 (29 Dec 2026, Nayan: "more interesting, suspense, mysterious, 30-35 seconds, why so short") — overrides v5/v6 length rules
- Length 30-35 s: 6 short lines, 65-90 Hindi words. Structure: 1 mystery (place + impossible-sounding fact, no name dump) -> 2 deepen it -> 3 legend/history (कथा है / मान्यता है) -> 4 a pause line that builds tension ("पर असली रहस्य तो अब है...") -> 5 the reveal (the best fact or the science) -> 6 a question back to the viewer (comment bait) that echoes line 1.
- Still never "ये है X मंदिर" as a dead intro, never a spoken share line (on-screen card + caption only), one hero number.
- Rewritten queue: pipeline/short/scripts_v3.json (reels 021-036; 020 posted 29 Dec as the short v6 version). Only facts in facts/2026-12-22-batch2.md.
- Visuals for 30-35 s: 5-6 scenes, a new picture every 4-6 s; the hook and at least one more scene use the 3D photo move (pipeline/3d/depth3d.py, TEAR=1.25 when the subject meets the sky); illustrations (flame, door) labelled चित्रण.
- Chatterbox (free voice, until ElevenLabs credits return on 13 Jan): 2 takes per line, keep the take with ASR match >= 0.9 (faster-whisper small), otherwise regenerate with a new seed or reword the hard word (छ clusters, "बादशाह").
