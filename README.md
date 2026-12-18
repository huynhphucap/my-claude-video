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
