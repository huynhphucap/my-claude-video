import { loadFont } from "@remotion/google-fonts/BeVietnamPro";
import { Audio } from "@remotion/media";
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

export const FPS = 30;

type SceneProps = { product: Product; len: number };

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
            // Gradient tròn thay cho filter blur: nhẹ hơn nhiều và không
            // làm trình duyệt vẽ lỗi khung hình (gây chớp khi render)
            width: 1100,
            height: 1100,
            background: `radial-gradient(circle, ${color} 0%, transparent 65%)`,
            opacity: 0.35,
            left: -10 + Math.sin(a + i * 2.1) * 350,
            top: 300 + i * 450 + Math.cos(a * 0.8 + i) * 200,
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

const Intro: React.FC<SceneProps> = ({ product, len }) => {
  const op = useFade(len);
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

const Reveal: React.FC<SceneProps> = ({ product, len }) => {
  const frame = useCurrentFrame();
  const op = useFade(len);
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

const Features: React.FC<SceneProps> = ({ product, len }) => {
  const op = useFade(len);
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
            delay={15 + i * FEATURE_STEP}
            color={product.color}
          />
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Cta: React.FC<SceneProps> = ({ product, len }) => {
  const frame = useCurrentFrame();
  const op = useFade(len, false);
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

/** Tiêu đề chung cho các cảnh phụ */
const SceneTitle: React.FC<{
  color: string;
  kicker: string;
  title: string;
}> = ({ color, kicker, title }) => {
  const p = usePop(0);
  return (
    <div
      style={{
        textAlign: "center",
        opacity: p,
        transform: `translateY(${(1 - p) * -60}px)`,
      }}
    >
      <div
        style={{
          fontSize: 40,
          fontWeight: 600,
          color,
          textTransform: "uppercase",
          letterSpacing: 3,
          filter: "brightness(1.5)",
        }}
      >
        {kicker}
      </div>
      <div
        style={{
          marginTop: 12,
          fontSize: 76,
          fontWeight: 800,
          color: "white",
          lineHeight: 1.15,
        }}
      >
        {title}
      </div>
    </div>
  );
};

/** Bảng thông số kỹ thuật */
const Specs: React.FC<SceneProps> = ({ product, len }) => {
  const op = useFade(len);
  const specs = product.specs ?? [];
  return (
    <AbsoluteFill
      style={{ opacity: op, padding: "120px 80px", justifyContent: "center" }}
    >
      <SceneTitle
        color={product.color}
        kicker="Thông số kỹ thuật"
        title={product.name}
      />
      <div
        style={{
          marginTop: 80,
          borderRadius: 36,
          overflow: "hidden",
          border: "2px solid rgba(255,255,255,0.18)",
        }}
      >
        {specs.map((s, i) => (
          <SpecRow
            key={s.label}
            label={s.label}
            value={s.value}
            delay={15 + i * SPEC_STEP}
            striped={i % 2 === 0}
          />
        ))}
      </div>
    </AbsoluteFill>
  );
};

const SpecRow: React.FC<{
  label: string;
  value: string;
  delay: number;
  striped: boolean;
}> = ({ label, value, delay, striped }) => {
  const p = usePop(delay, 16);
  return (
    <div
      style={{
        display: "flex",
        justifyContent: "space-between",
        gap: 40,
        padding: "32px 36px",
        background: striped
          ? "rgba(255,255,255,0.12)"
          : "rgba(255,255,255,0.05)",
        opacity: p,
        transform: `translateY(${(1 - p) * 40}px)`,
        fontSize: 42,
        color: "white",
      }}
    >
      <div style={{ color: "rgba(255,255,255,0.75)", whiteSpace: "nowrap" }}>
        {label}
      </div>
      <div
        style={{ fontWeight: 800, textAlign: "right", whiteSpace: "nowrap" }}
      >
        {value}
      </div>
    </div>
  );
};

/** Lưới ô "Dùng cho" hoặc "Vì sao chọn cửa hàng" */
const IconGrid: React.FC<{
  items: { icon: string; text: string }[];
  color: string;
}> = ({ items, color }) => (
  <div
    style={{
      marginTop: 90,
      display: "grid",
      gridTemplateColumns: "1fr 1fr",
      gap: 40,
    }}
  >
    {items.map((it, i) => (
      <GridCell
        key={it.text}
        {...it}
        color={color}
        delay={15 + i * GRID_STEP}
      />
    ))}
  </div>
);

const GridCell: React.FC<{
  icon: string;
  text: string;
  color: string;
  delay: number;
}> = ({ icon, text, color, delay }) => {
  const p = usePop(delay, 10);
  return (
    <div
      style={{
        background: "rgba(255,255,255,0.1)",
        border: "2px solid rgba(255,255,255,0.18)",
        borderTop: `12px solid ${color}`,
        borderRadius: 36,
        padding: "50px 30px",
        textAlign: "center",
        opacity: p,
        transform: `scale(${0.7 + p * 0.3})`,
      }}
    >
      <div style={{ fontSize: 110 }}>{icon}</div>
      <div
        style={{
          marginTop: 20,
          fontSize: 44,
          fontWeight: 600,
          color: "white",
          lineHeight: 1.25,
        }}
      >
        {text}
      </div>
    </div>
  );
};

const Uses: React.FC<SceneProps> = ({ product, len }) => {
  const op = useFade(len);
  return (
    <AbsoluteFill
      style={{ opacity: op, padding: "120px 80px", justifyContent: "center" }}
    >
      <SceneTitle
        color={product.color}
        kicker="Phù hợp cho"
        title="Dùng được nhiều việc"
      />
      <IconGrid items={product.uses ?? []} color={product.color} />
    </AbsoluteFill>
  );
};

const Reasons: React.FC<SceneProps> = ({ product, len }) => {
  const op = useFade(len);
  return (
    <AbsoluteFill
      style={{ opacity: op, padding: "120px 80px", justifyContent: "center" }}
    >
      <SceneTitle
        color={product.color}
        kicker="Vì sao chọn"
        title={product.shopName}
      />
      <IconGrid items={product.reasons ?? []} color={product.color} />
    </AbsoluteFill>
  );
};

// ---- Thời lượng các cảnh (30 frame = 1 giây) ----
const FEATURE_STEP = 40; // mỗi tính năng hiện cách nhau 1,3 giây
const SPEC_STEP = 20;
const GRID_STEP = 18;
const OVERLAP = 10; // các cảnh gối lên nhau 1/3 giây khi chuyển

type Scene = { key: string; len: number; Component: React.FC<SceneProps> };

/**
 * Danh sách cảnh của một sản phẩm. Cảnh nào không có dữ liệu
 * (specs, uses, reasons) thì bỏ qua, nên video dài ngắn tùy sản phẩm.
 */
const buildScenes = (p: Product): Scene[] => {
  const scenes: Scene[] = [
    { key: "intro", len: 90, Component: Intro },
    { key: "reveal", len: 150, Component: Reveal },
    {
      key: "features",
      len: 90 + p.features.length * FEATURE_STEP,
      Component: Features,
    },
  ];
  if (p.specs?.length) {
    scenes.push({
      key: "specs",
      len: 105 + p.specs.length * SPEC_STEP,
      Component: Specs,
    });
  }
  if (p.uses?.length) {
    scenes.push({
      key: "uses",
      len: 100 + p.uses.length * GRID_STEP,
      Component: Uses,
    });
  }
  if (p.reasons?.length) {
    scenes.push({
      key: "reasons",
      len: 100 + p.reasons.length * GRID_STEP,
      Component: Reasons,
    });
  }
  scenes.push({ key: "cta", len: 150, Component: Cta });
  return scenes;
};

/** Tổng thời lượng video (frame) */
export const getDuration = (p: Product) =>
  buildScenes(p).reduce((sum, s) => sum + s.len - OVERLAP, OVERLAP);

/** Nhạc nền: to dần lúc mở đầu, nhỏ dần ở 1,5 giây cuối */
const Music: React.FC<{ file: string }> = ({ file }) => {
  const { durationInFrames, fps } = useVideoConfig();
  return (
    <Audio
      src={staticFile(`music/${file}`)}
      loop
      volume={(f) =>
        MUSIC_VOLUME *
        interpolate(
          f,
          [0, fps * 0.5, durationInFrames - fps * 1.5, durationInFrames],
          [0, 1, 1, 0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
        )
      }
    />
  );
};

const MUSIC_VOLUME = 0.7;

export const ProductVideo: React.FC<{ product: Product }> = ({ product }) => {
  let from = 0;
  return (
    <AbsoluteFill style={{ fontFamily }}>
      <Background color={product.color} />
      {product.music ? <Music file={product.music} /> : null}
      {buildScenes(product).map(({ key, len, Component }) => {
        const start = from;
        from += len - OVERLAP;
        return (
          <Sequence key={key} from={start} durationInFrames={len}>
            <Component product={product} len={len} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
