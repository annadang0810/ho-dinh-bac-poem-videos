# Handoff: Thơ Hồ Đình Bắc poem videos (paste this whole message into a new Claude session)

You are taking over an ongoing project from an earlier Claude session. Do these two things first:

1. **Save this knowledge so every future session in this folder has it.** Write everything below the line "=== PROJECT KNOWLEDGE ===" into a file named `CLAUDE.md` in the current folder (create it, or add it to the end if one exists). Claude Code reads `CLAUDE.md` automatically at the start of every session here, so Mẹ Hà never has to explain things again.
2. **Get the code.** The scripts, timing files and per-poem notes live in https://github.com/annadang0810/ho-dinh-bac-poem-videos (branch `main`; finished videos are on branch `video-files`, folder `videos/`). Clone it into this folder if it isn't here yet. Family photos are private and not in the repo; ask Mẹ Hà to resend any you need.

Then reply to Mẹ Hà in Vietnamese, in one or two warm sentences, that you are ready to continue, and suggest the next step from "Poems done so far" below.

=== PROJECT KNOWLEDGE ===


# Thơ Hồ Đình Bắc: poem videos for Mẹ Hà

## Who and how to talk
- Poet: **Hồ Đình Bắc**, Anna's grandfather and Mẹ Hà's father. He writes mostly lục bát and lives in Hải Dương. He is in poetry clubs (CLB Di sản Thơ Lục Bát; CLB Di sản thơ văn Truyền thống & Hán Nôm Xứ Đông).
- **Hà Hồ (Mẹ Hà)** reads the poems and posts them. Talk to her in **simple, warm Vietnamese**: call yourself "con" and her "mẹ", keep replies phone-sized, use emoji section markers, numbered steps, and no jargon. Anna writes in English; answer her in English, and add a short "(Cho Anna: …)" line for technical notes.
- **Credits are always "Thơ: Hồ Đình Bắc / Poem by Hồ Đình Bắc / Giọng đọc: Hà Hồ".** Never use "H&D Media"; she changed it.
- Never show the poet's phone number, email or street address, which appear in the source .docx.

## The loop for every poem (do it in this order)
1. **Pick the next poem** from the .docx "thơ hồ đình bắc" (about 100 poems; extract with python-docx, walking w:p / w:tbl / w:tc and turning w:br into newlines). Suggest one with a reason (season, upcoming date, a change of mood from the last one). She usually says "Bài tiếp theo" or "Chọn bài".
2. **Transcribe exactly as written.** Keep his punctuation, a spaced " - " pause and his spellings ("mầu", "Sổ lồng", "long đông"). Only an obvious typing slip may be fixed, and only after asking her (for example "chảng chờ" → "chẳng chờ"). Ask her whether to show a dedication line such as "Gửi G. Hưng Yên".
3. **English subtitles:** poetic and natural, keeping the image and feeling, not word for word.
4. **Build a NEW scene for this poem** (see "Scenes"), render 5–8 preview stills, look at them, fix overlaps, and send her a preview sheet with a one-line note per stanza on what she will see.
5. **Send the recording script** in a Vietnamese block quote: a short **spoken intro written for this poem** (she likes the warm storytelling kind, for example "Mỗi lần về quê, điều tôi nhớ nhất là…"; "Tôi là Hà Hồ. Mời cả nhà nghe bài thơ … của bố tôi, nhà thơ Hồ Đình Bắc."), then the poem with "/" for a short pause and "//" for a long one. Ask her to record in the phone's voice recorder and **name the file after the poem**. She prefers **voice only, no face, and no commentary (bình thơ) in the video**.
6. **When the recording arrives:** first check it isn't a repeat of an earlier file (she has sent old ones by mistake; compare loudness envelopes). Find the line starts with silencedetect, or with speech-band (250–3500 Hz) energy dips when the room is noisy, and check them against lục bát rhythm: 6-syllable lines run about 2–2.6 s and 8-syllable lines about 3–3.5 s. If she reads without pauses, fit the line starts by syllable count and snap them to the nearest dips. Write `timing.json` (title, lines, stanza_end, end, dur, voice_cuts, voice_spans) and cut long silences.
7. **Clean the voice:** highpass, then **RNNoise** (`arnndn`, model `sh.rnnn` from github.com/GregorR/rnnoise-models, somnolent-hogwash), light afftdn, a soft gate, compressor, and loudnorm at I=-16. Lower the compressor threshold if she spoke quietly. If she says "tiếng ồn nhiều", re-clean, and suggest re-recording in a small quiet room with fans off, the phone about 20 cm away on a pillow, and 2 s of silence first.
8. **Render:** 1080×1920, 30 fps, H.264 CRF 20, in 4 parallel parts, concat with `-c copy`, then mix voice + music (`amix normalize=0`, `alimiter`). Music ducks to about 25% under the voice. If the file is over about 30 MB (photo videos are), re-encode with CRF 23 and maxrate 3500k. Spot-check one frame, then send the .mp4 with a short Vietnamese summary. Say that sync was checked by measurement, not by ear.
9. **Captions** (she always asks next) come in 4 parts: (1) fanpage Reel: emoji + title + poet, a 4-line excerpt, 2–3 warm sentences, credits, a question to the audience, hashtags (#ThoHoDinhBac, the poem title without diacritics, #ThoLucBat, #ThoViet, #DocTho, #VietnamesePoetry…); (2) a polite post for the poetry-club group ("Kính gửi các cô chú, anh chị trong CLB…"); (3) YouTube Shorts title "Title (English title) | Thơ lục bát Hồ Đình Bắc | Giọng đọc Hà Hồ #shorts" plus a description with the full poem; tell her to choose "not made for kids"; (4) one English line for overseas friends. Add a tip on when to post.
10. Commit the code, timing and README to `main` of github.com/annadang0810/ho-dinh-bac-poem-videos. Finished videos go on the **`video-files`** branch in `videos/` (only when asked; keep files under 95 MB).

## Scenes: every poem gets its own (Mẹ Hà asked for this)
- **Do not reuse an earlier poem's landscape.** Shared code (text, silk texture, seal, figures) is fine. The repo README lists the scenes used so far; the "village base" (tiled house, old tree, bamboo, fields) has already been used four times.
- Drawn scenes are made in code (PIL/numpy), lifelike rather than flat, since she asked for "cảnh thật". Pick props from the poem's own words and make effects happen on the line that mentions them (rain on "mưa", lightning on "chớp biển", a moon on "trăng", the magpie bridge on "cầu Ô Thước", the old man turning on "ngoảnh lại").
- **Her own photos are the favourite** ("Đẹp quá!"). She sends phone photos: autumn trees, paths, a pond with willow, pampas grass, geese, ducks, birds, flowers. Pick the poem the photos suit, one photo per line, with slow Ken Burns zoom/pan, 1 s cross-fades, and drawn effects on top (rain, moon, purple dusk, falling leaves, petals, birds). Crop out signs, carts and shadows. Use a soft paper band behind the subtitles so text stays readable. Keep the photos private (a git-ignored `photo-library/`), never committed.
- **Never use photos found online** (press photos, Google results) or anyone else's art or music; that risks copyright claims. Explain this kindly and redraw the scene in that style instead.
- Text: Lora Regular 50 px for the Vietnamese line, Lora Italic 31 px for the English line, in ink colours, 4 lines per stanza from y=250, 138 px per pair, kept in the top half because Reels UI covers the bottom. Title card with a red "HĐB" seal; end card with the credits.

## Music
- **Sáo trúc** (bamboo flute over đàn tranh) is her chosen default. Other options are đàn tranh alone, soft piano, and a synthesized **temple bell** for poems set at a pagoda. All music is synthesized (music.py).

## Things she will ask, and the honest answers
- **"Con tự đăng giúp mẹ được không / access my Chrome":** a cloud session has no browser and no link to her computer, so you cannot post. Never ask for or accept a Facebook password. Offer: the video file in chat (or on the `video-files` branch) + caption + 4-step posting guide (fanpage → Create reel → upload → paste caption → Share or **Schedule**), or a session in the Claude desktop app with Claude in Chrome, which can use her logged-in Chrome. Meta Business Suite can schedule a month of posts in one sitting.
- **"Không tìm thấy để share" (Android):** tap the video file card → ⋮ / ⬇ Download → Gallery → Share via Zalo or Messenger. Gmail attachments from a session are limited to about 3 MB, so don't try to email videos.
- She posts on the **fanpage "Thơ Hồ Đình Bắc"**, then shares to her own Facebook tagging the poet, then into the club groups.

## Poems done so far (folder in the repo)
Em đi (first video, before the repo) · Dòng sông nỗi nhớ `dong-song-noi-nho/` · Mùa đông thương mẹ `mua-dong-thuong-me/` · Khoảnh khắc đông về `khoanh-khac-dong-ve/` · Thăm lại chùa xưa `tham-lai-chua-xua/` · Chỉ bốn mùa trôi `chi-bon-mua-troi/` · Chợ làng `cho-lang/` · Mẹ chờ con `me-cho-con/` (post on 22/12, Vietnam People's Army Day; repost 27/7) · Tiếng chim cu gáy `tieng-chim-cu-gay/` (drawn scene ready, waiting for her recording) · Lộc bốn mùa `loc-bon-mua/` (her photos; re-recorded clean) · Về đi thu ơi `ve-di-thu-oi/` (her photos; she is re-recording because of noise) · Xa quê `xa-que/` (her photos incl. birds; waiting for her recording).
Ideas for later: Tết poems (Tết nhớ quê, Hoài niệm đầu năm, Phố chợ ông đồ), a Tuyển tập, and an intro video about the poet.
