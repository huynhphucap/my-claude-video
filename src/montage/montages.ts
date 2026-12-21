import { MontageData } from "./types";

/**
 * VIDEO GHÉP TỪ CLIP QUAY THẬT — mỗi mục là một video.
 * Chép clip vào public/clips/<tên>/, rồi khai báo thứ tự, độ dài,
 * phụ đề và chữ nổi bật cho từng clip ở đây.
 */
export const montages: MontageData[] = [
  {
    id: "ghep-keo-cat-canh",
    shopName: "Cửa hàng Kim Long",
    contact: "Ib ngay page",
    address: "Xã Lộc Ninh, Tây Ninh",
    color: "#0097a7",
    music: "soi-dong.mp3",
    musicVolume: 0.65,
    // Bỏ đoạn dạo đầu nhẹ; canh để nhạc bùng lên đúng lúc hiện màn kết
    musicStartSec: 4.86,
    clipVolume: 0.35,
    clips: [
      {
        file: "clips/keo-cat-canh/1.mp4",
        frames: 88,
        badge: { text: "Kéo cắt cành dùng pin", at: 4 },
        captions: [
          { text: "Làm vườn nhàn tênh", at: 0 },
          { text: "Xem ngay nhé!", at: 45 },
        ],
      },
      {
        file: "clips/keo-cat-canh/2.mp4",
        frames: 182,
        badge: { text: "Nhỏ gọn", at: 20 },
        captions: [
          { text: "Cầm gọn trong một tay", at: 0 },
          { text: "Thao tác đơn giản", at: 70 },
          { text: "Ai cũng dùng được", at: 125 },
        ],
      },
      {
        file: "clips/keo-cat-canh/3.mp4",
        frames: 111,
        badge: { text: "Pin 36V", at: 10 },
        captions: [
          { text: "Pin sạc Lithium 36V MAX", at: 0 },
          { text: "Dùng pin, không vướng dây", at: 55 },
        ],
      },
      {
        file: "clips/keo-cat-canh/4.mp4",
        frames: 211,
        badge: { text: "Cắt nhanh", at: 15 },
        captions: [
          { text: "Lưỡi kéo đóng mở liên tục", at: 0 },
          { text: "Cắt cành nhanh gọn", at: 75 },
          { text: "Làm vườn đỡ vất vả", at: 145 },
        ],
      },
      {
        file: "clips/keo-cat-canh/5.mp4",
        frames: 75,
        captions: [{ text: "Có sẵn tại Cửa hàng Kim Long", at: 0 }],
      },
    ],
  },
];
