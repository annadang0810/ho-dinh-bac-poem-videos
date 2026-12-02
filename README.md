# Thơ Hồ Đình Bắc: illustrated poem videos

Illustrated, bilingual (Vietnamese + English) videos of poems by Hồ Đình Bắc, read by Hà Hồ, for Facebook Reels, the "Thơ Hồ Đình Bắc" fanpage and YouTube Shorts (1080×1920, 30 fps). Pictures are drawn by code, or come from photos the family took themselves (kept privately, not committed). Music is synthesized. Nothing is taken from the internet, so there are no copyright claims.

Each folder holds one poem: `silk.py` (the scene and renderer), `music.py`, `timing.json` (line times from the recording) and a `README.md` with the poem, the English subtitles, the recording script and the render steps. Finished videos are kept on the `video-files` branch, not on `main`. Family photos live in the git-ignored `photo-library/` folder (and per-poem `photos/` folders) and are never committed.

## House rules

- **Every poem gets its own scene.** Hà Hồ asked that the pictures change from poem to poem so the videos never feel repetitive. Do not reuse an earlier poem's landscape. Shared code (text, silk texture, seal, figures) may be reused.
- Copy the poem exactly as the poet wrote it. Only obvious typing slips are corrected, and only after asking the family (for example "chảng" → "chẳng" in Chợ làng).
- Never show the poet's phone number, email or address, which appear in the source document.
- Credits: "Thơ: Hồ Đình Bắc" / "Poem by Hồ Đình Bắc" / "Giọng đọc: Hà Hồ".
- Each recording opens with a short spoken intro written for that poem. Hà Hồ prefers the warm, storytelling kind.
- Voice: recordings made at home pick up room noise. Clean them with RNNoise (`arnndn`, model `sh.rnnn`; see `ve-di-thu-oi/README.md`) before mixing.
- Music: sáo trúc by default, as Hà Hồ chose. Other styles are đàn tranh, piano, and a temple bell for poems set at a pagoda.

## Scenes used so far (pick something different next time)

| Poem | Folder | Scene |
|---|---|---|
| Em đi | (first video, made before this repo) | silk-painting autumn path, woman in áo dài walking away |
| Dòng sông nỗi nhớ | `dong-song-noi-nho/` | silk-painting Red River, sail boat, longan tree, rain and lightning |
| Mùa đông thương mẹ | `mua-dong-thuong-me/` | lifelike winter village house, mother in the doorway, storm, Tết peach blossom |
| Khoảnh khắc đông về | `khoanh-khac-dong-ve/` | same village base: moonlit river, mustard greens, couple in the fields |
| Thăm lại chùa xưa | `tham-lai-chua-xua/` | hillside pagoda, white stupa, stone stairs, pines |
| Chỉ bốn mùa trôi | `chi-bon-mua-troi/` | village base through four seasons, old man looking back |
| Chợ làng | `cho-lang/` | banyan tree, village gate and bamboo hedge, dawn market sellers |
| Mẹ chờ con | `me-cho-con/` | village base, mother at the door, memory of the southern battlefield, soldier in a dream |
| Tiếng chim cu gáy | `tieng-chim-cu-gay/` | high-rise city with a bird cage; open rice fields, dike road, winding river |
| Lộc bốn mùa | `loc-bon-mua/` | **Hà Hồ's own photos**: daisies, hydrangeas, chrysanthemums, autumn tree; collage at the end |
| Về đi thu ơi | `ve-di-thu-oi/` | **Hà Hồ's own photos**: autumn park paths, crape myrtles, willow pond, big sky; moon, purple dusk, Ngâu rain, magpie bridge |
| Xa quê | `xa-que/` | **Hà Hồ's own photos** (in `photo-library/`): pampas grass, geese, ducks by the pond, golden and red trees; sun, moon, purple dusk, geese flying away |

The village base (house, old tree, bamboo, fields) has been used four times already. New poems should use other settings: the sea and fishing boats, a ferry landing, a mountain village, a festival, a lotus pond, a market town, a school, the city, and so on.
