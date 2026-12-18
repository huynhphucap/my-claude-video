export type Product = {
  /** Mã dùng để render: npx remotion render <id> */
  id: string;
  /** Tên cửa hàng hiện ở đầu và cuối video */
  shopName: string;
  /** Loại sản phẩm, ví dụ "Gia dụng", "Điện", "Nước", "Dụng cụ" */
  category: string;
  /** Tên sản phẩm */
  name: string;
  /** Câu giới thiệu ngắn, 1 dòng */
  tagline: string;
  /**
   * Ảnh sản phẩm: đặt file vào thư mục public/products/ rồi ghi tên file,
   * ví dụ "noi-com.png" (nên dùng PNG nền trong suốt).
   * Để trống thì video dùng biểu tượng `emoji` thay cho ảnh.
   */
  image?: string;
  /** Biểu tượng tạm khi chưa có ảnh */
  emoji: string;
  /** 3-4 tính năng nổi bật, mỗi dòng ngắn gọn */
  features: { icon: string; text: string }[];
  /** Thông số kỹ thuật (không bắt buộc), ví dụ { label: "Công suất", value: "450W" } */
  specs?: { label: string; value: string }[];
  /** Dùng cho việc gì (không bắt buộc), nên 4 ô */
  uses?: { icon: string; text: string }[];
  /** Lý do chọn cửa hàng (không bắt buộc), nên 4 ô */
  reasons?: { icon: string; text: string }[];
  /** Giá bán, ví dụ "890.000đ" */
  price: string;
  /** Giá gốc (gạch ngang), để trống nếu không giảm giá */
  oldPrice?: string;
  /** Cách liên hệ: số điện thoại, Zalo, hoặc "Ib ngay page" */
  contact: string;
  /** Địa chỉ cửa hàng */
  address: string;
  /**
   * Nhạc nền: tên file trong public/music/, ví dụ "soi-dong.mp3".
   * Để trống thì video không có nhạc.
   */
  music?: string;
  /** Màu chủ đạo của video (mã màu) */
  color: string;
};
