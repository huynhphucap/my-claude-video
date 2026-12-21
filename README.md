# Video giới thiệu sản phẩm

Mỗi sản phẩm (nồi cơm điện, bóng đèn, máy khoan, ống nước...) thành một video
dọc 9:16, dài 20-37 giây tùy lượng thông tin, hợp với TikTok, Facebook Reels, YouTube Shorts, Zalo.
Tất cả dùng chung một mẫu, chỉ khác thông tin sản phẩm.

Các cảnh: tên cửa hàng và tên sản phẩm → ảnh sản phẩm → điểm nổi bật →
thông số kỹ thuật (`specs`) → dùng cho việc gì (`uses`) → vì sao chọn cửa
hàng (`reasons`) → giá và liên hệ. Ba cảnh có tên trong ngoặc là không bắt
buộc: sản phẩm nào không điền thì video bỏ cảnh đó và ngắn lại.

## Thêm một sản phẩm

1. Mở `src/products.ts`, chép một mục có sẵn rồi sửa: `id` (không dấu,
   không khoảng trắng, ví dụ `may-say-toc`), tên, câu giới thiệu, 3-4 tính
   năng, giá, màu chủ đạo.
2. Ảnh sản phẩm: chép file vào `public/products/` (nên dùng PNG nền trong
   suốt), rồi ghi tên file vào ô `image`. Chưa có ảnh thì video dùng biểu
   tượng `emoji`.
3. Thông tin cửa hàng (tên, số điện thoại, địa chỉ) sửa một lần ở `SHOP`
   đầu file.

## Lệnh

```bash
npm install          # lần đầu
npm run dev          # mở trình xem trước trên trình duyệt
npm run render -- may-say-toc   # render 1 video ra out/may-say-toc.mp4
npm run render:all   # render tất cả sản phẩm ra thư mục out/
```

Mẫu video nằm ở `src/ProductVideo.tsx` (thời lượng từng cảnh ở đầu file).

## Nhạc nền

Mọi video dùng chung bài `public/music/soi-dong.mp3`: nhạc sôi động 124 BPM,
do `scripts/make-music.py` tự soạn nên không vướng bản quyền. Chạy lại
`python3 scripts/make-music.py` (cần `numpy` và `ffmpeg`) sau khi đổi `BPM`,
`SEED` hay vòng hợp âm để ra bài khác.

Muốn dùng bài khác: chép file mp3 vào `public/music/`, rồi sửa `music` trong
`SHOP` (cho mọi video) hoặc ghi `music` riêng cho một sản phẩm. Chỉ dùng
nhạc bạn có quyền sử dụng (nhạc miễn phí bản quyền hoặc đã mua), vì
TikTok/Facebook có thể tắt tiếng hoặc gỡ video dùng nhạc có bản quyền.

## Video ghép từ clip quay thật

`src/montage/` ghép nhiều clip điện thoại thành một video kiểu TikTok review:
zoom giật và chớp sáng mỗi lần chuyển cảnh, tiếng vút, phụ đề vàng bật từng
chữ, chữ nổi bật phía trên, màn kết thông tin cửa hàng, nhạc nền.

Thêm video mới: chép clip vào `public/clips/<tên>/`, rồi khai báo trong
`src/montage/montages.ts` (thứ tự clip, độ dài tính bằng frame, phụ đề, chữ
nổi bật). Xem độ dài clip: `ffprobe -v error -show_entries format=duration clip.mp4`
rồi nhân 30. Hiệu ứng âm thanh tạo bằng `python3 scripts/make-sfx.py`.

```bash
npm run render -- ghep-keo-cat-canh
```

## Video quảng cáo TikTok dựng bằng Python + FFmpeg

`tiktok_ad/build_ad.py` dựng video quảng cáo có thuyết minh tiếng Việt, phụ đề
và nhạc nền từ một file JSON kịch bản. Xem `tiktok_ad/README.md`.

```bash
python3 tiktok_ad/build_ad.py tiktok_ad/products/keo-cat-canh.json
```
