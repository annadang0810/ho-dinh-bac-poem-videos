# Lộc bốn mùa — The Gifts of the Four Seasons

Thơ: Hồ Đình Bắc (2009) · Giọng đọc: Hà Hồ

This is the first video built on **Hà Hồ's own photos** instead of drawn scenes. The photos belong to the family and are kept privately in `photos/` (git-ignored, not committed):

| File | Photo | Used for |
|---|---|---|
| `cuc-hoa-mi.jpg` | small white daisies in a glass vase (cropped to cut out a balloon and chairs) | line 1, spring |
| `cam-tu-cau.jpg` | pink and blue hydrangeas in the garden | line 2, summer rain |
| `cuc-cam.jpg` | orange-red chrysanthemums (cropped to cut out the street behind) | line 3, night |
| `cay-thu.jpg` | a big autumn tree under a blue sky | the closing collage |

To re-render, put the four photos back in `photos/` (or point `PHOTO_DIR` at them).

## Lời thơ / Poem

| Tiếng Việt | English subtitle |
|---|---|
| Mắt em cười như hoa cỏ mùa xuân | Your smiling eyes are spring's flowers in the grass |
| Khi em khóc ngỡ mưa chan ngày hạ | When you cry, it feels like summer rain pouring down |
| Một thoáng dỗi hờn đêm nghiêng gối nhớ | One moment's sulk, a night of pillows tilted with longing |
| Lộc bốn mùa em có cả trong anh | In me, you hold the gifts of all four seasons |

## Kịch bản ghi âm

```
Có những người, chỉ cần nhìn thấy là thấy cả bốn mùa trong đó. /
Tôi là Hà Hồ. Mời cả nhà nghe bài thơ "Lộc bốn mùa" của bố tôi, nhà thơ Hồ Đình Bắc. //

Mắt em cười như hoa cỏ mùa xuân /
Khi em khóc ngỡ mưa chan ngày hạ /
Một thoáng dỗi hờn đêm nghiêng gối nhớ /
Lộc bốn mùa em có cả trong anh.
```

## How the video is built

- **During the intro:** the title card sits over the hydrangeas, then the chrysanthemums, then the daisies, each with a slow zoom and pan (Ken Burns) and 1.2 s cross-fades.
- **Lines 1–3:** each line gets its own photo. Rain falls on the hydrangeas for "mưa chan ngày hạ". For "đêm nghiêng gối nhớ" the chrysanthemums darken to night with a vignette and a warm lamp glow.
- **Line 4:** "Lộc bốn mùa". A collage of the four photos builds tile by tile over a blurred background while petals drift down.
- **Text:** a soft paper band at the top keeps the subtitles readable over busy photos, and a lighter silk weave covers the whole frame.
- **Music:** sáo trúc.

## Render

The recording is noisy (room noise around -45 dB), so the pauses were found on speech-band energy (250–3500 Hz). The four lines start at 22.4, 25.7, 29.2 and 33.2 s in the recording. The whole recording [0.3, 38.0] s is kept and starts at video t = 0.8 s.

**Re-recording:** Hà Hồ re-recorded the poem in a quieter room (noise floor about -59 dB). The current `timing.json` follows the new take: kept [6.0, 38.6] s, lines at 22.84, 26.22, 29.74 and 33.84 s, and RNNoise at mix 0.85 because the take is already clean.

**Noise (first take):** Hà Hồ heard too much background noise in the first version. The voice is now cleaned with RNNoise (`arnndn`, model `sh.rnnn`, downloaded from https://raw.githubusercontent.com/GregorR/rnnoise-models/master/somnolent-hogwash-2018-09-01/sh.rnnn and not committed), then a light FFT denoise and a soft gate. Noise in the pauses dropped from about -24 dB to below -50 dB.

```bash
python3 music.py music.wav sao
ffmpeg -i voice.m4a -af "atrim=0.3:38.0,asetpts=N/SR/TB,afade=t=in:d=0.2,highpass=f=100,lowpass=f=7500,arnndn=m=sh.rnnn:mix=1,afftdn=nf=-30:nr=10,agate=threshold=0.02:ratio=4:attack=5:release=250:range=0.1,acompressor=threshold=-24dB:ratio=3:attack=10:release=200,loudnorm=I=-16:TP=-1.5:LRA=11,adelay=800:all=1,aresample=44100,aformat=channel_layouts=stereo" voice_clean.wav
for r in "0 11.83 p1" "11.83 23.66 p2" "23.66 35.49 p3" "35.49 47.3 p4"; do set -- $r; python3 silk.py full $1 $2 $3.mp4 & done; wait
printf "file '%s'\n" p1.mp4 p2.mp4 p3.mp4 p4.mp4 > list.txt
ffmpeg -f concat -i list.txt -i voice_clean.wav -i music.wav -filter_complex "[1:a][2:a]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -movflags +faststart loc-bon-mua.mp4
```
