import { Product } from "./types";

/**
 * DANH SÁCH SẢN PHẨM — mỗi mục là một video.
 * Thêm sản phẩm mới: chép một mục bên dưới, đổi `id` (không dấu, không
 * khoảng trắng) và nội dung. Thông tin cửa hàng dùng chung ở SHOP.
 *
 * Các sản phẩm dưới đây là VÍ DỤ, giá và thông số chỉ để minh họa.
 */
const SHOP = {
  shopName: "Điện Nước Gia Dụng ABC",
  phone: "0900 000 000",
  address: "123 Đường ABC, Quận 1",
};

export const products: Product[] = [
  {
    ...SHOP,
    id: "noi-com-dien",
    category: "Gia dụng",
    name: "Nồi cơm điện 1.8L",
    tagline: "Cơm chín đều, dẻo thơm mỗi ngày",
    emoji: "🍚",
    features: [
      { icon: "🔥", text: "Nấu nhanh, chín đều" },
      { icon: "🛡️", text: "Lòng nồi chống dính" },
      { icon: "⏰", text: "Giữ ấm tự động 12 giờ" },
      { icon: "🏠", text: "Phù hợp gia đình 4-6 người" },
    ],
    price: "690.000đ",
    oldPrice: "850.000đ",
    color: "#e4572e",
  },
  {
    ...SHOP,
    id: "bong-den-led",
    category: "Điện",
    name: "Bóng đèn LED 12W",
    tagline: "Sáng hơn, tiết kiệm điện hơn",
    emoji: "💡",
    features: [
      { icon: "⚡", text: "Tiết kiệm 80% điện năng" },
      { icon: "☀️", text: "Ánh sáng trắng, không chói" },
      { icon: "⏳", text: "Tuổi thọ 25.000 giờ" },
    ],
    price: "45.000đ",
    color: "#f2a541",
  },
  {
    ...SHOP,
    id: "may-khoan",
    category: "Dụng cụ",
    name: "Máy khoan cầm tay 650W",
    tagline: "Khoan tường, khoan gỗ, khoan sắt",
    emoji: "🛠️",
    features: [
      { icon: "💪", text: "Động cơ 650W mạnh mẽ" },
      { icon: "🔄", text: "Đảo chiều, chỉnh tốc độ" },
      { icon: "🧰", text: "Kèm bộ mũi khoan" },
      { icon: "✅", text: "Bảo hành 12 tháng" },
    ],
    price: "590.000đ",
    oldPrice: "690.000đ",
    color: "#2a7fde",
  },
];
