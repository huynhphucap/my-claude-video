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
  // Nhạc nền dùng chung (public/music/). Muốn đổi bài: chép file mp3 vào
  // public/music/ rồi sửa tên ở đây, hoặc ghi `music` riêng cho từng sản phẩm.
  music: "soi-dong.mp3",
  // Cảnh "Vì sao chọn Cửa hàng Kim Long", dùng chung cho mọi video
  reasons: [
    { icon: "📦", text: "Nguồn gốc, xuất xứ rõ ràng" },
    { icon: "🛡️", text: "Bảo hành minh bạch" },
    { icon: "💬", text: "Tư vấn chọn thiết bị phù hợp" },
    { icon: "🚚", text: "Giao hàng, hướng dẫn sử dụng" },
  ],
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
    name: "Máy khoan Makita 6413",
    tagline: "Gọn nhẹ, khoan khỏe, bền bỉ",
    image: "khoan-makita.png",
    emoji: "🛠️",
    features: [
      { icon: "⚡", text: "Công suất 450W mạnh mẽ" },
      { icon: "🔧", text: "Đầu kẹp tự động, thay mũi nhanh" },
      { icon: "✋", text: "Tay cầm bọc cao su, chống trơn" },
      { icon: "🏗️", text: "Khoan gỗ, sắt, nhựa" },
    ],
    specs: [
      { label: "Model", value: "6413" },
      { label: "Loại máy", value: "Khoan điện có dây" },
      { label: "Công suất", value: "450W" },
      { label: "Đầu kẹp", value: "1,5–10 mm" },
      { label: "Khoan thép tối đa", value: "10 mm" },
      { label: "Khoan gỗ tối đa", value: "25 mm" },
      { label: "Tốc độ không tải", value: "0–3.400 vòng/phút" },
      { label: "Trọng lượng", value: "1,3 kg" },
      { label: "Dây điện", value: "2 m" },
      { label: "Kích thước", value: "234 × 64 × 183 mm" },
    ],
    uses: [
      { icon: "🖼️", text: "Treo tranh, lắp kệ" },
      { icon: "🪑", text: "Đóng, sửa đồ gỗ" },
      { icon: "🔩", text: "Khoan sắt, tôn mỏng" },
      { icon: "🏠", text: "Sửa chữa trong nhà" },
    ],
    price: "IB BÁO GIÁ",
    color: "#0097a7",
  },
];
