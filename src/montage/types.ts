export type MontageClip = {
  /** Đường dẫn trong public/, ví dụ "clips/keo-cat-canh/1.mp4" */
  file: string;
  /** Bỏ qua bao nhiêu frame đầu clip (để lấy một đoạn giữa clip) */
  trimBefore?: number;
  /** Độ dài clip tính bằng frame (30 frame = 1 giây) */
  frames: number;
  /** Phụ đề: `at` là frame bắt đầu hiện, tính từ đầu clip */
  captions: { text: string; at: number }[];
  /** Chữ nổi bật bật lên phía trên (không bắt buộc) */
  badge?: { text: string; at: number };
};

export type MontageData = {
  id: string;
  clips: MontageClip[];
  shopName: string;
  contact: string;
  address: string;
  /** Màu chủ đạo cho chữ nổi bật và màn kết */
  color: string;
  /** Tên file nhạc trong public/music/ */
  music: string;
  musicVolume: number;
  /** Bỏ qua bao nhiêu giây đầu bài nhạc (để vào thẳng đoạn sôi động) */
  musicStartSec: number;
  /** Âm lượng tiếng gốc của clip (0 = tắt) */
  clipVolume: number;
};
