# Về đi thu ơi — Come Back, Autumn

Thơ: Hồ Đình Bắc (7/2011) · Giọng đọc: Hà Hồ

The poem is built on **Hà Hồ's own autumn photos**: winding park paths, crape myrtles in gold and red, a willow by a pond, a big tree, and open sky. The photos are kept privately in `photos/` (git-ignored). The golf-course sign and box in two of the photos are cropped out.

There are 14 lines, shown as three stanzas of four and a closing couplet. They are copied exactly as the poet wrote them, including the closing "..".

## Lời thơ / Poem

| Tiếng Việt | English subtitle |
|---|---|
| Về đi thu vẫn còn son | Come back, autumn, while you are still young |
| Nắng thu giờ mới viền tròn đám mây | Autumn sun has only just rimmed the clouds |
| Gió thu thoảng chút heo may | The autumn wind carries a hint of chill |
| Trăng thu một mảnh hao gầy xa xôi | The autumn moon, a thin sliver far away |
| | |
| Về đi thu chớm sang rồi | Come back, autumn has just begun |
| Hoàng hôn nhuộm tím chân trời xa xăm | Dusk dyes the distant horizon purple |
| Về đi cơ hội trong năm | Come back, this is the one chance in the year |
| Mưa ngâu chỉ có một lần mà thôi | The Ngâu rain falls only once a year |
| | |
| Thương tình cách trở xa xôi | Pity a love kept so far apart |
| Em đừng lỗi hẹn để trời không mưa | Don't break your promise and leave the sky dry |
| Chân cầu Ô Thước đang chờ | At the foot of the Magpie Bridge, I wait |
| Về đi đừng để bao giờ cách xa | Come back, let us never be apart again |
| | |
| Mưa Ngâu tháng bẩy nhạt nhoà. | The Ngâu rain of the seventh month blurs all. |
| Về đi thu hỡi xót xa tình buồn.. | Come back, autumn, aching with a sorrowful love.. |

(The Ngâu rain and the Magpie Bridge come from the legend of Ngưu Lang and Chức Nữ, who meet once a year on the seventh day of the seventh lunar month.)

## Photo per line, and effects

| Line | Photo | Effect |
|---|---|---|
| title | big tree, then the orange canopy | slow zoom |
| 1 | orange canopy (tan-cam) | |
| 2 | path with sun breaking through the clouds (duong-nang-may) | |
| 3 | willow by the pond (lieu-ho) | leaves blowing on the heo may wind |
| 4 | path under a blue sky (duong-troi-xanh) | dusk and a thin crescent moon |
| 5 | crape myrtles (cay-vang-1) | falling leaves |
| 6 | wide sky over the trees (troi-may) | purple dusk on the horizon |
| 7 | crape myrtles (cay-vang-2) | falling leaves |
| 8 | willow by the pond | the Ngâu rain |
| 9 | path under grey clouds (duong-may-xam) | |
| 10 | big tree (cay-lon) | light rain |
| 11 | sun through the clouds | dusk; a bridge of glowing magpies gathers into an arch |
| 12 | path under a blue sky | |
| 13 | willow by the pond | long Ngâu rain |
| 14 | orange canopy | leaves on the wind to the end |

The music is sáo trúc. Text sits on a soft paper band at the top, as in `loc-bon-mua/`.

## Render

`timing.json` holds the line start times from Hà Hồ's recording. She read most lines without long pauses, so each line start was fitted by syllable count (6 or 8 per line) within each block of speech and then snapped to the nearest dip in speech-band energy (250–3500 Hz). Almost every expected boundary landed within 0.2 s of a dip. The recording is not in the repo. It is trimmed to [0.3, 67.6] s and starts at video t = 0.8 s.

**Noise:** Hà Hồ heard too much background noise in the first version. The voice is now cleaned with RNNoise (`arnndn`, model `sh.rnnn`, downloaded from https://raw.githubusercontent.com/GregorR/rnnoise-models/master/somnolent-hogwash-2018-09-01/sh.rnnn and not committed), then a light FFT denoise and a soft gate. Noise in the pauses dropped from about -24 dB to below -50 dB.

```bash
python3 music.py music.wav sao
ffmpeg -i voice.m4a -af "atrim=0.3:67.6,asetpts=N/SR/TB,afade=t=in:d=0.2,highpass=f=100,lowpass=f=7500,arnndn=m=sh.rnnn:mix=1,afftdn=nf=-30:nr=10,agate=threshold=0.02:ratio=4:attack=5:release=250:range=0.1,acompressor=threshold=-24dB:ratio=3:attack=10:release=200,loudnorm=I=-16:TP=-1.5:LRA=11,adelay=800:all=1,aresample=44100,aformat=channel_layouts=stereo" voice_clean.wav
for r in "0 19.51 p1" "19.51 39.02 p2" "39.02 58.53 p3" "58.53 78.04 p4"; do set -- $r; python3 silk.py full $1 $2 $3.mp4 & done; wait
printf "file '%s'\n" p1.mp4 p2.mp4 p3.mp4 p4.mp4 > list.txt
ffmpeg -f concat -i list.txt -i voice_clean.wav -i music.wav -filter_complex "[1:a][2:a]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -movflags +faststart ve-di-thu-oi.mp4
```
