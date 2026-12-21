import { loadFont } from "@remotion/google-fonts/BeVietnamPro";
import { Audio } from "@remotion/media";
import React from "react";
import {
  AbsoluteFill,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { MontageData } from "./types";

const { fontFamily } = loadFont("normal", {
  weights: ["600", "800", "900"],
  subsets: ["vietnamese", "latin"],
});

export const END_CARD = 105; // màn kết 3,5 giây

export const getMontageDuration = (m: MontageData) =>
  m.clips.reduce((s, c) => s + c.frames, 0) + END_CARD;

const usePop = (delay = 0, damping = 10) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: { damping } });
};

/** Phụ đề vàng, từng chữ bật lên lần lượt (kiểu video TikTok review) */
const Caption: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.split(" ");
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        bottom: 330,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        gap: "0 22px",
        textAlign: "center",
      }}
    >
      {words.map((w, i) => {
        const p = spring({
          frame: frame - i * 3,
          fps,
          config: { damping: 9, stiffness: 220 },
        });
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              fontSize: 82,
              fontWeight: 900,
              textTransform: "uppercase",
              color: "#ffe600",
              lineHeight: 1.2,
              transform: `scale(${p}) translateY(${(1 - p) * 30}px)`,
              opacity: Math.min(1, p * 2),
              textShadow:
                "0 0 6px #000, 0 0 3px #000, 4px 4px 0 #000, -4px 4px 0 #000, 4px -4px 0 #000, -4px -4px 0 #000, 0 0 40px rgba(255,200,0,0.6)",
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

/** Chữ nổi bật ở phía trên, bật ra rồi lắc nhẹ */
const Badge: React.FC<{ text: string; color: string }> = ({ text, color }) => {
  const frame = useCurrentFrame();
  const p = usePop(0, 8);
  const wiggle = Math.sin(frame / 4) * 1.5;
  return (
    <div
      style={{
        position: "absolute",
        top: 230,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          background: color,
          color: "white",
          fontSize: 96,
          fontWeight: 900,
          padding: "18px 56px",
          borderRadius: 28,
          border: "8px solid white",
          textTransform: "uppercase",
          letterSpacing: 2,
          transform: `scale(${p}) rotate(${-4 + wiggle}deg)`,
          boxShadow: "0 20px 50px rgba(0,0,0,0.55)",
          textShadow: "4px 4px 0 rgba(0,0,0,0.35)",
          textAlign: "center",
          maxWidth: 900,
          lineHeight: 1.1,
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** Chớp sáng khi chuyển cảnh: lóe trắng ấm rồi tắt dần */
const Flash: React.FC<{ warm: boolean }> = ({ warm }) => {
  const frame = useCurrentFrame();
  const op = interpolate(frame, [0, 2, 10], [0, 0.9, 0], {
    extrapolateRight: "clamp",
  });
  const sweep = interpolate(frame, [0, 10], [-30, 60], {
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill
      style={{
        opacity: op,
        background: warm
          ? `radial-gradient(circle at ${sweep}% 40%, #fff6d0 0%, #ffb347 35%, rgba(255,120,0,0) 75%)`
          : "radial-gradient(circle at 50% 50%, #ffffff 0%, rgba(255,255,255,0.6) 50%, rgba(255,255,255,0) 90%)",
      }}
    />
  );
};

const ClipScene: React.FC<{
  src: string;
  trimBefore: number;
  frames: number;
  volume: number;
}> = ({ src, trimBefore, frames, volume }) => {
  const frame = useCurrentFrame();
  const punch = usePop(0, 14);
  // Zoom giật lúc vào cảnh + zoom chậm suốt cảnh
  const scale =
    (1.18 - punch * 0.18) * interpolate(frame, [0, frames], [1, 1.07]);
  return (
    <AbsoluteFill style={{ backgroundColor: "black", overflow: "hidden" }}>
      <OffthreadVideo
        src={src}
        trimBefore={trimBefore}
        volume={volume}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale})`,
        }}
      />
      {/* Tối nhẹ phía dưới để phụ đề dễ đọc */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(to bottom, rgba(0,0,0,0.25) 0%, rgba(0,0,0,0) 25%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};

const EndCard: React.FC<{ m: MontageData }> = ({ m }) => {
  const logo = usePop(0, 9);
  const t1 = usePop(12);
  const t2 = usePop(22);
  const t3 = usePop(32);
  const frame = useCurrentFrame();
  const pulse = 1 + Math.sin(frame / 5) * 0.04;
  const initials = m.shopName
    .replace(/^Cửa hàng\s*/i, "")
    .split(" ")
    .map((w) => w[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 35%, ${m.color} 0%, #0d0d17 70%)`,
        alignItems: "center",
        justifyContent: "center",
        textAlign: "center",
        gap: 40,
        padding: 80,
        color: "white",
      }}
    >
      <div
        style={{
          width: 300,
          height: 300,
          borderRadius: "50%",
          background: "linear-gradient(135deg, #ffe600, #ff9f1c)",
          color: "#1b1b2f",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 140,
          fontWeight: 900,
          border: "10px solid white",
          transform: `scale(${logo}) rotate(${(1 - logo) * -90}deg)`,
          boxShadow: "0 30px 70px rgba(0,0,0,0.5)",
        }}
      >
        {initials}
      </div>
      <div
        style={{
          fontSize: 92,
          fontWeight: 900,
          textTransform: "uppercase",
          color: "#ffe600",
          opacity: t1,
          transform: `translateY(${(1 - t1) * 60}px)`,
          textShadow: "4px 4px 0 #000",
          lineHeight: 1.1,
        }}
      >
        {m.shopName}
      </div>
      <div
        style={{
          fontSize: 66,
          fontWeight: 800,
          background: "white",
          color: "#1b1b2f",
          padding: "16px 48px",
          borderRadius: 999,
          opacity: t2,
          transform: `scale(${t2 * pulse})`,
        }}
      >
        💬 {m.contact}
      </div>
      <div
        style={{
          fontSize: 48,
          fontWeight: 600,
          opacity: t3,
          transform: `translateY(${(1 - t3) * 40}px)`,
        }}
      >
        📍 {m.address}
      </div>
    </AbsoluteFill>
  );
};

export const Montage: React.FC<{ m: MontageData }> = ({ m }) => {
  const { durationInFrames, fps } = useVideoConfig();
  let from = 0;
  const starts = m.clips.map((c) => {
    const s = from;
    from += c.frames;
    return s;
  });
  const endStart = from;
  const cuts = [...starts.slice(1), endStart];

  return (
    <AbsoluteFill style={{ fontFamily, backgroundColor: "black" }}>
      {m.clips.map((c, i) => (
        <Sequence
          key={`${c.file}-${i}`}
          from={starts[i]}
          durationInFrames={c.frames}
        >
          <ClipScene
            src={staticFile(c.file)}
            trimBefore={c.trimBefore ?? 0}
            frames={c.frames}
            volume={m.clipVolume}
          />
          {c.captions.map((cap, j) => {
            const next = c.captions[j + 1]?.at ?? c.frames;
            return (
              <Sequence
                key={cap.text}
                from={cap.at}
                durationInFrames={next - cap.at}
              >
                <Caption text={cap.text} />
              </Sequence>
            );
          })}
          {c.badge ? (
            <Sequence from={c.badge.at}>
              <Badge text={c.badge.text} color={m.color} />
              <Audio src={staticFile("sfx/pop.wav")} volume={0.7} />
            </Sequence>
          ) : null}
        </Sequence>
      ))}

      <Sequence from={endStart}>
        <EndCard m={m} />
      </Sequence>

      {/* Chớp sáng + tiếng vút ở mỗi lần chuyển cảnh */}
      {cuts.map((at, i) => (
        <Sequence key={`fx-${at}`} from={at} durationInFrames={12}>
          <Flash warm={i % 2 === 0} />
        </Sequence>
      ))}
      {cuts.map((at) => (
        <Sequence key={`sfx-${at}`} from={Math.max(0, at - 8)}>
          <Audio src={staticFile("sfx/whoosh.wav")} volume={0.6} />
        </Sequence>
      ))}
      <Sequence>
        <Audio src={staticFile("sfx/hit.wav")} volume={0.7} />
      </Sequence>
      <Sequence from={endStart}>
        <Audio src={staticFile("sfx/hit.wav")} volume={0.7} />
      </Sequence>

      <Audio
        src={staticFile(`music/${m.music}`)}
        trimBefore={Math.round(m.musicStartSec * fps)}
        loop
        volume={(f) =>
          m.musicVolume *
          interpolate(
            f,
            [0, fps * 0.3, durationInFrames - fps * 1.5, durationInFrames],
            [0, 1, 1, 0],
            { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
          )
        }
      />
    </AbsoluteFill>
  );
};
