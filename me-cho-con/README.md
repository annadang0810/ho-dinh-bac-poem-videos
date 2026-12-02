# Mẹ chờ con — A Mother Waits for Her Son

Thơ: Hồ Đình Bắc · Giọng đọc: Hà Hồ

A mother waits more than forty years for her son, a soldier who never came home from the southern battlefield. A good day to post it is 22/12, Vietnam People's Army Day (Ngày thành lập Quân đội nhân dân Việt Nam), or 27/7.

The poem has 18 lục bát lines, shown as four stanzas of four and a closing couplet.

## Lời thơ / Poem

| Tiếng Việt | English subtitle |
|---|---|
| Mẹ ngồi tựa cửa nhìn mây | Mother sits against the door, watching the clouds |
| Cuối chiều hiu hắt đếm ngày dần trôi | In the forlorn late afternoon she counts the passing days |
| Mắt mờ nhìn phía xa xôi | Her dim eyes gaze toward the far horizon |
| Ngày qua tháng lại thương nơi con nằm | Day after day, month after month, grieving where her son lies |
| | |
| Chiến trường xưa quá xa xăm | The old battlefield is so far away |
| Mênh mông một dải phương nam nơi nào | Somewhere in the vast stretch of the South |
| Tìm đâu bãi thấp đồi cao | Where among the low plains and high hills, |
| Rừng xanh núi đỏ nơi nào thấy con? | Where in green forests and red mountains is her son? |
| | |
| Tháng năm thân mẹ héo mòn | Year after year her body withers away |
| Cạn khô nước mắt chờ con không về | Her tears run dry, waiting for a son who never returns |
| Bốn mươi năm lẻ xa quê | More than forty years away from home |
| Sao con chẳng một lần về con ơi | Why have you never once come back, my son? |
| | |
| Mẹ thành mây trắng lưng trời | Mother becomes a white cloud across the sky |
| Thành rừng cây để che nơi con nằm | Becomes a forest to shade the place where you lie |
| Đợi con cạn cả tháng năm | She has waited for you through all the years |
| Đông tàn xuân đến hè sang thu về | Winter fades, spring comes, summer passes, autumn returns |
| | |
| Bốn mùa mòn mỏi nơi quê | Four seasons wear her down, there at home |
| Thôi đành hẹn gặp con về trong mơ! | Now she can only hope to meet you in her dreams! |

## Kịch bản ghi âm (chỉ giọng)

`/` = ngừng ngắn · `//` = ngừng lâu (khoảng 2 giây)

```
Có những người mẹ đã ngồi tựa cửa đợi con suốt cả cuộc đời, từ ngày con lên đường ra trận. /
Tôi là Hà Hồ. Xin mời cả nhà cùng nghe bài thơ "Mẹ chờ con" của bố tôi, nhà thơ Hồ Đình Bắc. //

Mẹ ngồi tựa cửa nhìn mây /
Cuối chiều hiu hắt đếm ngày dần trôi /
Mắt mờ nhìn phía xa xôi /
Ngày qua tháng lại thương nơi con nằm //

Chiến trường xưa quá xa xăm /
Mênh mông một dải phương nam nơi nào /
Tìm đâu bãi thấp đồi cao /
Rừng xanh núi đỏ nơi nào thấy con? //

Tháng năm thân mẹ héo mòn /
Cạn khô nước mắt chờ con không về /
Bốn mươi năm lẻ xa quê /
Sao con chẳng một lần về con ơi //

Mẹ thành mây trắng lưng trời /
Thành rừng cây để che nơi con nằm /
Đợi con cạn cả tháng năm /
Đông tàn xuân đến hè sang thu về //

Bốn mùa mòn mỏi nơi quê /
Thôi đành hẹn gặp con về trong mơ!
```

## Scene

The scene is the lifelike village from `chi-bon-mua-troi/`, kept in a grey late autumn turning to winter for the long wait.

- **Stanza 1:** dusk with clouds drifting. The old mother, with white hair in a bun and a brown áo, sits on her doorstep leaning on the door frame, her hand at her cheek. She stays there for the whole poem.
- **Stanza 2:** the memory of the battlefield. Green forest and red earth ("rừng xanh núi đỏ") spread over the far mountains, faded and misty.
- **Stanza 3:** night falls and the lamp is lit in the house.
- **Stanza 4:** a great white cloud gathers on "Mẹ thành mây trắng". The old tree fills with leaves on "Thành rừng cây". On "Đông tàn xuân đến hè sang thu về" the year turns round once: bare winter, spring blossom, summer green, autumn gold.
- **Closing couplet:** on "hẹn gặp con về trong mơ" a soft light appears, and her son, a young soldier in olive uniform and a pith helmet (mũ cối), walks up the path toward the house, half transparent, then fades.
- **Music:** sáo trúc.

## Render

`timing.json` holds the line start times taken from Hà Hồ's recording. They were found with pause detection, and each line was checked against the lục bát rhythm: 6-syllable lines run about 2–2.6 s and 8-syllable lines about 3–3.5 s in this slower reading. The stanzas list 4, 4, 4, 4 and 2 line times. The recording is not in the repo. It opens with 10 s of silence, so it is trimmed to [9.6, 95.6] s and starts at video t = 0.8 s. The recording is quiet, so the compressor threshold is lowered to -28 dB before loudnorm.

```bash
python3 music.py music.wav sao
ffmpeg -i voice.m4a -af "atrim=9.6:95.6,asetpts=N/SR/TB,afade=t=in:d=0.2,highpass=f=80,afftdn=nf=-30,acompressor=threshold=-28dB:ratio=3:attack=10:release=200,loudnorm=I=-16:TP=-1.5:LRA=11,adelay=800:all=1,aresample=44100,aformat=channel_layouts=stereo" voice_clean.wav
for r in "0 24.38 p1" "24.38 48.76 p2" "48.76 73.14 p3" "73.14 97.5 p4"; do set -- $r; python3 silk.py full $1 $2 $3.mp4 & done; wait
printf "file '%s'\n" p1.mp4 p2.mp4 p3.mp4 p4.mp4 > list.txt
ffmpeg -f concat -i list.txt -i voice_clean.wav -i music.wav -filter_complex "[1:a][2:a]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -movflags +faststart me-cho-con.mp4
```
