// Render toàn bộ sản phẩm trong src/products.ts ra thư mục out/
// Cách dùng: npm run render:all
// Thêm tùy chọn của Remotion phía sau, ví dụ:
//   npm run render:all -- --browser-executable=/duong/dan/chrome
import { execFileSync } from "node:child_process";

const extra = process.argv.slice(2);
const npx = process.platform === "win32" ? "npx.cmd" : "npx";
const ids = execFileSync(
  npx,
  ["remotion", "compositions", "--quiet", ...extra],
  {
    encoding: "utf8",
    shell: process.platform === "win32",
  },
)
  .trim()
  .split(/\s+/)
  .filter(Boolean);

console.log(`Sẽ render ${ids.length} video: ${ids.join(", ")}`);
for (const id of ids) {
  console.log(`\n▶ ${id}`);
  execFileSync(npx, ["remotion", "render", id, `out/${id}.mp4`, ...extra], {
    stdio: "inherit",
    shell: process.platform === "win32",
  });
}
console.log("\nXong! Video nằm trong thư mục out/");
