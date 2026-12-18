import { loadFont } from "@remotion/google-fonts/BeVietnamPro";
import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Product } from "./types";

const { fontFamily } = loadFont("normal", {
  weights: ["400", "600", "800"],
  subsets: ["vietnamese", "latin"],
});

// Mốc thời gian các cảnh (tính bằng frame, 30 frame = 1 giây)
export const FPS = 30;
const INTRO = { from: 0, len: 75 };
const REVEAL = { from: 65, len: 125 };
const FEATURES = { from: 180, len: 180 };
const CTA = { from: 350, len: 100 };
export const DURATION = CTA.from + CTA.len; // 450 frame = 15 giây

/** Mờ dần vào lúc bắt đầu và mờ dần ra lúc kết thúc một cảnh */
const useFade = (len: number, fadeOut = true) => {
  const frame = useCurrentFrame();
  const inOp = interpolate(frame, [0, 10], [0, 1], {
    extrapolateRight: "clamp",
  });
  const outOp = fadeOut
    ? interpolate(frame, [len - 10, len], [1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 1;
  return Math.min(inOp, outOp);
};

const usePop = (delay = 0, damping = 12) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: { damping } });
};

const Background: React.FC<{ color: string }> = ({ color }) => {
  const frame = useCurrentFrame();
  const a = frame / 60;
  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(160deg, ${color} 0%, #1b1b2f 65%, #0d0d17 100%)`,
      }}
    >
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            width: 700,
            height: 700,
            borderRadius: "50%",
            background: color,
            opacity: 0.25,
            filter: "blur(120px)",
            left: 190 + Math.sin(a + i * 2.1) * 350,
            top: 500 + i * 450 + Math.cos(a * 0.8 + i) * 200,
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

/** Ảnh sản phẩm, hoặc biểu tượng tạm nếu chưa có ảnh */
const ProductVisual: React.FC<{ product: Product; size: number }> = ({
  product,
  size,
}) => {
  if (product.image) {
    return (
      <Img
        src={staticFile(`products/${product.image}`)}
        style={{
          width: size,
          height: size,
          objectFit: "contain",
          flexShrink: 0,
          filter: "drop-shadow(0 40px 60px rgba(0,0,0,0.5))",
        }}
      />
    );
  }
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: "50%",
        flexShrink: 0,
        background: "rgba(255,255,255,0.95)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontSize: size * 0.55,
        boxShadow: "0 40px 80px rgba(0,0,0,0.45)",
      }}
    >
      {product.emoji}
    </div>
  );
};

const Pill: React.FC<{ color: string; children: React.ReactNode }> = ({
  color,
  children,
}) => (
  <div
    style={{
      background: color,
      color: "white",
      padding: "14px 36px",
      borderRadius: 999,
      fontSize: 38,
      fontWeight: 800,
      letterSpacing: 4,
      textTransform: "uppercase",
    }}
  >
    {children}
  </div>
);

const Intro: React.FC<{ product: Product }> = ({ product }) => {
  const op = useFade(INTRO.len);
  const shop = usePop(0);
  const name = usePop(18, 10);
  return (
    <AbsoluteFill
      style={{
        opacity: op,
        alignItems: "center",
        justifyContent: "center",
        gap: 50,
        padding: 80,
        textAlign: "center",
      }}
    >
      <div
        style={{
          fontSize: 44,
          fontWeight: 600,
          color: "rgba(255,255,255,0.85)",
          transform: `translateY(${(1 - shop) * -60}px)`,
          opacity: shop,
        }}
      >
        {product.shopName}
      </div>
      <div style={{ transform: `scale(${shop})` }}>
        <Pill color={product.color}>{product.category}</Pill>
      </div>
      <div
        style={{
          fontSize: 110,
          fontWeight: 800,
          color: "white",
          lineHeight: 1.15,
          transform: `scale(${0.6 + name * 0.4})`,
          opacity: name,
        }}
      >
        {product.name}
      </div>
    </AbsoluteFill>
  );
};

const Reveal: React.FC<{ product: Product }> = ({ product }) => {
  const frame = useCurrentFrame();
  const op = useFade(REVEAL.len);
  const pop = usePop(0, 9);
  const text = usePop(20);
  const float = Math.sin(frame / 12) * 15;
  return (
    <AbsoluteFill
      style={{
        opacity: op,
        alignItems: "center",
        justifyContent: "center",
        padding: 80,
        textAlign: "center",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 330,
          width: 900,
          height: 900,
          borderRadius: "50%",
          border: `6px dashed ${product.color}`,
          opacity: 0.6 * pop,
          transform: `rotate(${frame * 0.8}deg) scale(${pop})`,
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 430,
          transform: `scale(${pop}) translateY(${float}px)`,
        }}
      >
        <ProductVisual product={product} size={700} />
      </div>
      <div
        style={{
          position: "absolute",
          top: 1330,
          left: 80,
          right: 80,
          opacity: text,
          transform: `translateY(${(1 - text) * 80}px)`,
        }}
      >
        <div style={{ fontSize: 84, fontWeight: 800, color: "white" }}>
          {product.name}
        </div>
        <div
          style={{
            marginTop: 24,
            fontSize: 48,
            color: "rgba(255,255,255,0.85)",
          }}
        >
          {product.tagline}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const FeatureRow: React.FC<{
  icon: string;
  text: string;
  delay: number;
  color: string;
}> = ({ icon, text, delay, color }) => {
  const p = usePop(delay, 14);
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 36,
        background: "rgba(255,255,255,0.1)",
        border: "2px solid rgba(255,255,255,0.18)",
        borderLeft: `14px solid ${color}`,
        borderRadius: 32,
        padding: "34px 44px",
        opacity: p,
        transform: `translateX(${(1 - p) * 500}px)`,
      }}
    >
      <div style={{ fontSize: 72 }}>{icon}</div>
      <div style={{ fontSize: 52, fontWeight: 600, color: "white" }}>
        {text}
      </div>
    </div>
  );
};

const Features: React.FC<{ product: Product }> = ({ product }) => {
  const op = useFade(FEATURES.len);
  const head = usePop(0);
  return (
    <AbsoluteFill
      style={{ opacity: op, padding: "120px 80px", justifyContent: "center" }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 40,
          opacity: head,
          transform: `translateY(${(1 - head) * -60}px)`,
        }}
      >
        <ProductVisual product={product} size={260} />
        <div>
          <div
            style={{
              fontSize: 40,
              fontWeight: 600,
              color: product.color,
              textTransform: "uppercase",
              letterSpacing: 3,
              filter: "brightness(1.4)",
            }}
          >
            Điểm nổi bật
          </div>
          <div
            style={{
              fontSize: 64,
              fontWeight: 800,
              color: "white",
              lineHeight: 1.15,
            }}
          >
            {product.name}
          </div>
        </div>
      </div>
      <div
        style={{
          marginTop: 90,
          display: "flex",
          flexDirection: "column",
          gap: 40,
        }}
      >
        {product.features.map((f, i) => (
          <FeatureRow
            key={f.text}
            icon={f.icon}
            text={f.text}
            delay={15 + i * 22}
            color={product.color}
          />
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Cta: React.FC<{ product: Product }> = ({ product }) => {
  const frame = useCurrentFrame();
  const op = useFade(CTA.len, false);
  const price = usePop(5, 8);
  const info = usePop(25);
  const pulse = 1 + Math.sin(frame / 5) * 0.03;
  return (
    <AbsoluteFill
      style={{
        opacity: op,
        alignItems: "center",
        justifyContent: "center",
        textAlign: "center",
        padding: 80,
        gap: 40,
      }}
    >
      <ProductVisual product={product} size={380} />
      <div style={{ fontSize: 60, fontWeight: 800, color: "white" }}>
        {product.name}
      </div>
      {product.oldPrice ? (
        <div
          style={{
            fontSize: 52,
            color: "rgba(255,255,255,0.6)",
            textDecoration: "line-through",
          }}
        >
          {product.oldPrice}
        </div>
      ) : null}
      <div
        style={{
          background: "#ffd23f",
          color: "#1b1b2f",
          fontSize: 120,
          fontWeight: 800,
          padding: "20px 70px",
          borderRadius: 40,
          transform: `scale(${price * pulse}) rotate(-3deg)`,
          boxShadow: "0 30px 60px rgba(0,0,0,0.4)",
        }}
      >
        {product.price}
      </div>
      <div
        style={{
          marginTop: 30,
          opacity: info,
          transform: `translateY(${(1 - info) * 60}px)`,
          color: "white",
        }}
      >
        <div style={{ fontSize: 58, fontWeight: 800 }}>
          💬 {product.contact}
        </div>
        <div
          style={{
            marginTop: 20,
            fontSize: 42,
            color: "rgba(255,255,255,0.85)",
          }}
        >
          📍 {product.address}
        </div>
        <div style={{ marginTop: 40 }}>
          <Pill color={product.color}>{product.shopName}</Pill>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const ProductVideo: React.FC<{ product: Product }> = ({ product }) => {
  return (
    <AbsoluteFill style={{ fontFamily }}>
      <Background color={product.color} />
      <Sequence from={INTRO.from} durationInFrames={INTRO.len}>
        <Intro product={product} />
      </Sequence>
      <Sequence from={REVEAL.from} durationInFrames={REVEAL.len}>
        <Reveal product={product} />
      </Sequence>
      <Sequence from={FEATURES.from} durationInFrames={FEATURES.len}>
        <Features product={product} />
      </Sequence>
      <Sequence from={CTA.from} durationInFrames={CTA.len}>
        <Cta product={product} />
      </Sequence>
    </AbsoluteFill>
  );
};
