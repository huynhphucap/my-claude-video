# Video quảng cáo TikTok bằng Python + FFmpeg

`build_ad.py` dựng một video quảng cáo dọc 9:16 (1080x1920, 30 fps) từ clip
quay thật của sản phẩm. Video có:

- cảnh mở đầu cắt nhanh nhiều góc máy kèm câu hỏi lớn (giữ người xem 3 giây đầu)
- zoom chậm trên từng clip, chuyển cảnh kiểu zoom giật + chớp sáng hoặc lia ngang
- tiêu đề và nhãn tính năng bật ra có hiệu ứng
- lời thuyết minh tiếng Việt (giọng Edge TTS), phụ đề tô sáng từng chữ đang đọc
- cảnh "Vì sao nên chọn" liệt kê ưu điểm, cảnh kêu gọi "Inbox ngay"
- nhạc nền tự giảm âm lượng khi có lời đọc, tiếng vút/bật ở mỗi chuyển cảnh
- âm lượng chuẩn -14 LUFS cho TikTok, file phụ đề `.srt` đi kèm

## Chạy

```bash
pip install -r tiktok_ad/requirements.txt   # lần đầu (cần có ffmpeg)
python3 tiktok_ad/build_ad.py tiktok_ad/products/keo-cat-canh.json
```

Kết quả: `output/video_tiktok_quang_cao.mp4` và `output/video_tiktok_quang_cao.srt`.

Xem thử vài khung hình trước khi dựng cả video (nhanh hơn nhiều):

```bash
python3 tiktok_ad/build_ad.py tiktok_ad/products/keo-cat-canh.json --stills 0.5,5,12,25
```

Không có mạng thì thêm `--tts none`: video không có lời đọc, phụ đề chạy theo
thời gian ước lượng.

## Làm video cho sản phẩm khác

1. Chép clip vào `public/clips/<tên-sản-phẩm>/` (quay dọc càng tốt).
2. Chép `tiktok_ad/products/keo-cat-canh.json` thành file mới rồi sửa:
   - `output`: tên file video xuất ra
   - `color`, `accent`: màu chủ đạo và màu nhấn (mã màu)
   - `shop`: tên cửa hàng, cách liên hệ, địa chỉ
   - `voice.pronounce`: chữ khó đọc và cách đọc, ví dụ `{"LISHEN": "Li Sen"}`
     (phụ đề vẫn hiện chữ gốc)
   - `subtitle_keep`: cụm từ không được ngắt dòng ở giữa trong phụ đề
   - `scenes`: danh sách cảnh theo thứ tự (xem bên dưới)
3. Chạy lệnh dựng với file JSON mới.

Thời lượng mỗi cảnh tự khớp theo độ dài lời đọc, nên chỉ cần viết lời thoại;
clip ngắn hơn lời đọc sẽ tự quay chậm lại.

### Các loại cảnh

`"type": "clip"`: cảnh video.

| Trường | Ý nghĩa |
|---|---|
| `clip`, `start`, `length` | file clip, giây bắt đầu, số giây lấy |
| `shots` | thay cho `clip`: nhiều đoạn clip cắt nhanh trong một cảnh (dùng cho mở đầu) |
| `zoom` | `[đầu, cuối]`, ví dụ `[1.0, 1.2]` là zoom vào chậm 20% |
| `focus` | `[x, y]` từ 0 đến 1: điểm zoom vào (0.5, 0.5 là giữa khung) |
| `mask_below` | che phần dưới khung từ vị trí y này (0..1) bằng nền tối, để giấu đồ vật không liên quan |
| `voice` | lời thuyết minh (cũng là phụ đề) |
| `headline` | 1-2 dòng tiêu đề lớn; `headline_style`: `hook` (câu mở đầu), `tag` (nhãn nhỏ có chấm đỏ) |
| `badge`, `badge_icon` | nhãn tính năng; biểu tượng: `check`, `power`, `bolt`, `battery`, `pin` |
| `badge_y`, `sub_y` | đổi vị trí nhãn và phụ đề cho riêng cảnh này |
| `transition` | chuyển sang cảnh sau: `punch` (zoom giật) hoặc `whip` (lia ngang) |
| `min_duration` | độ dài tối thiểu (giây) |

Bố cục khung (chữ không đè lên hình): thêm vào đầu file JSON
`"layout": {"mode": "framed", "panel": [40, 640, 1040, 1880], "headline_y": 230, "badge_y": 320, "sub_y": 500}`.
Video nằm trong khung viền `panel` (x trái, y trên, x phải, y dưới), tiêu đề và phụ đề ở dải
nền mờ phía trên. Mỗi cảnh có thể đổi riêng `panel`, `headline_y`, `badge_y`, `sub_y`.
Xem chỗ trống trước khi đặt chữ: `--stills 1,5,9 --clean` (ảnh không có chữ).

Bố cục "dời hình" (video vẫn tràn ngang, chữ không đè lên hình): thêm
`"layout": {"mode": "drop", "drop": 360, "headline_y": 215, "badge_y": 275, "sub_y": 425}`.
Video được dời xuống `drop` px, phía trên là nền mờ hòa vào video để đặt chữ; phần bị
cắt ở đáy là chỗ TikTok hiện chú thích. Mỗi cảnh có thể đổi riêng `drop`, `fade_bottom`
(từ y này video mờ dần, dành chỗ cho nút bấm ở cảnh kết), `headline_y`, `badge_y`, `sub_y`.

Hiệu ứng thêm lên hình: `"effects": ["snow", "sparkle"]` (tuyết rơi, ánh sao
lấp lánh), đặt cho cả video ở đầu file JSON hoặc cho riêng từng cảnh.

`"type": "checklist"`: nền là clip làm mờ, tiêu đề `title` và danh sách
`items` hiện lần lượt.

`"type": "cta"`: cảnh kêu gọi mua hàng với tên cửa hàng, nút `button`, dòng
`sub` và địa chỉ; `tail` là số giây giữ lại cuối video. Tùy chọn: `script`
(chữ viết tay lớn, ví dụ "Merry Christmas"), `kicker`, `title`, `button_y`.

## Các video mẫu

- `products/keo-cat-canh.json`: quảng cáo kéo cắt cành dùng pin
- `products/noel-kim-long.json`: chúc mừng Giáng sinh, mời ghé cửa hàng (giọng
  nam, tuyết rơi, nhạc Jingle Bells do `scripts/make-jingle.py` tự phối)

## Lưu ý nội dung

- Chỉ ghi thông số, công dụng, giá, bảo hành mà bạn chắc chắn đúng.
- Chưa có giá thì giữ lời kêu gọi kiểu "Inbox nhận báo giá".
- Nhạc nền mặc định `public/music/soi-dong.mp3` là nhạc tự soạn, không vướng
  bản quyền. Đổi nhạc thì sửa `music.file`; `music.start` là giây bắt đầu lấy nhạc.
- Giọng đọc lấy từ dịch vụ đọc của Microsoft Edge qua thư viện `edge-tts`,
  cần mạng tới `speech.platform.bing.com`. Giọng nam: đổi `voice.name` thành
  `vi-VN-NamMinhNeural`. Lời đọc được lưu tạm ở `tiktok_ad/.cache/`.
