import { Product } from "./types";

/**
 * DANH SÁCH SẢN PHẨM — mỗi mục là một video.
 * Thêm sản phẩm mới: chép một mục bên dưới, đổi `id` (không dấu, không
 * khoảng trắng) và nội dung. Thông tin cửa hàng dùng chung ở SHOP.
 *
 * Nồi cơm điện và bóng đèn là VÍ DỤ, giá và thông số chỉ để minh họa.
 */
const SHOP = {
  shopName: "Cửa hàng Kim Long",
  contact: "Ib ngay page",
  address: "Xã Lộc Ninh, Tây Ninh",
  // Bỏ dấu // ở các dòng dưới và sửa cho đúng cửa hàng, để mọi video
  // có thêm cảnh "Vì sao chọn Cửa hàng Kim Long":
  // reasons: [
  //   { icon: "✅", text: "Hàng chính hãng" },
  //   { icon: "🛡️", text: "Bảo hành tận nơi" },
  //   { icon: "🚚", text: "Giao hàng tận nhà" },
  //   { icon: "💰", text: "Giá tốt nhất khu vực" },
  // ],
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
    specs: [
      { label: "Dung tích", value: "1.8 lít" },
      { label: "Công suất", value: "700W" },
      { label: "Lòng nồi", value: "Hợp kim chống dính" },
      { label: "Bảo hành", value: "12 tháng" },
    ],
    uses: [
      { icon: "🍚", text: "Nấu cơm" },
      { icon: "🥣", text: "Nấu cháo" },
      { icon: "🥟", text: "Hấp bánh, rau" },
      { icon: "🍲", text: "Hầm, nấu canh" },
    ],
    // Ví dụ cảnh "Vì sao chọn" — chỉ để xem thử, chưa phải thông tin thật
    reasons: [
      { icon: "✅", text: "Hàng chính hãng" },
      { icon: "🛡️", text: "Bảo hành tận nơi" },
      { icon: "🚚", text: "Giao hàng tận nhà" },
      { icon: "💰", text: "Giá tốt khu vực" },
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
    id: "may-khoan-makita",
    category: "Dụng cụ",
    name: "Máy khoan Makita",
    tagline: "Gọn nhẹ, khoan khỏe, bền bỉ",
    image: "khoan-makita.png",
    emoji: "🛠️",
    features: [
      { icon: "🔧", text: "Đầu kẹp tự động, thay mũi nhanh" },
      { icon: "✋", text: "Tay cầm bọc cao su, chống trơn" },
      { icon: "🏗️", text: "Khoan gỗ, sắt, nhựa" },
    ],
    uses: [
      { icon: "🖼️", text: "Treo tranh, lắp kệ" },
      { icon: "🪑", text: "Đóng, sửa đồ gỗ" },
      { icon: "🔩", text: "Khoan sắt, tôn mỏng" },
      { icon: "🏠", text: "Sửa chữa trong nhà" },
    ],
    price: "Ib báo giá",
    color: "#0097a7",
  },
];
