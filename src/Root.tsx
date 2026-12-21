import { Composition } from "remotion";
import { FPS, getDuration, ProductVideo } from "./ProductVideo";
import { products } from "./products";
import { getMontageDuration, Montage } from "./montage/Montage";
import { montages } from "./montage/montages";

// Mỗi sản phẩm trong src/products.ts thành một video dọc 9:16 (1080x1920),
// dài 20-35 giây tùy lượng thông tin, hợp với TikTok, Facebook Reels, YouTube Shorts, Zalo.
export const RemotionRoot: React.FC = () => {
  return (
    <>
      {products.map((product) => (
        <Composition
          key={product.id}
          id={product.id}
          component={ProductVideo}
          durationInFrames={getDuration(product)}
          fps={FPS}
          width={1080}
          height={1920}
          defaultProps={{ product }}
        />
      ))}
      {montages.map((m) => (
        <Composition
          key={m.id}
          id={m.id}
          component={Montage}
          durationInFrames={getMontageDuration(m)}
          fps={FPS}
          width={1080}
          height={1920}
          defaultProps={{ m }}
        />
      ))}
    </>
  );
};
