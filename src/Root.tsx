import { Composition } from "remotion";
import { DURATION, FPS, ProductVideo } from "./ProductVideo";
import { products } from "./products";

// Mỗi sản phẩm trong src/products.ts thành một video dọc 9:16 (1080x1920),
// hợp với TikTok, Facebook Reels, YouTube Shorts, Zalo.
export const RemotionRoot: React.FC = () => {
  return (
    <>
      {products.map((product) => (
        <Composition
          key={product.id}
          id={product.id}
          component={ProductVideo}
          durationInFrames={DURATION}
          fps={FPS}
          width={1080}
          height={1920}
          defaultProps={{ product }}
        />
      ))}
    </>
  );
};
