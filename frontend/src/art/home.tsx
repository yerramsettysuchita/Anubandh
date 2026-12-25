import { INK, outline, paint } from "./ink";

type Place = { x: number; y: number };

export function Window({ x, y, night = false }: Place & { night?: boolean }) {
  return (
    <g transform={`translate(${x} ${y})`} {...outline}>
      <rect width="190" height="210" rx="4" fill={paint.teak} />
      <rect x="14" y="14" width="162" height="182" fill={night ? "#2C3A66" : paint.sky} />
      <g strokeWidth="2">
        <circle cx="136" cy="54" r="17" fill={night ? "#FBF3DC" : "#F6D98B"} stroke="none" />
        <path d="M14 150q40-22 84-8t78-6v60H14z" fill={night ? "#24492F" : paint.leaf} />
        <path d="M58 158q8-46-2-86h9q12 42 5 86z" fill={paint.teak} />
        <path
          d="M61 74q-30-18-46 6q24-8 46-6zq-22 6-28 30q14-22 28-30zq4-30 34-28q-22 8-34 28zq30-8 42 16q-20-14-42-16zq20 12 16 36q-8-22-16-36z"
          fill={paint.leafDark}
        />
        <path d="M92 196v-34l34-24 38 24v34z" fill={night ? "#FFCF70" : "#F0D9B0"} />
        <path d="M84 166l42-32 48 32-4 6-44-28-38 28z" fill={paint.coral} />
      </g>
      <path d="M95 14v182M14 105h162" strokeWidth="9" />
      <path d="M95 14v182M14 105h162" stroke={paint.teak} strokeWidth="4" />
      <path d="M-14 208h218v14H-14z" fill={paint.teak} />
    </g>
  );
}

/** Brass vessels on a teak shelf. */
export function Shelf({ x, y }: Place) {
  return (
    <g transform={`translate(${x} ${y})`} {...outline}>
      <path d="M20 106l14 26M170 106l-14 26" strokeWidth="8" />
      <path d="M0 96h190v14H0z" fill={paint.teak} />
      <g fill={paint.brass}>
        <path d="M22 96c-20-16-12-42 8-46v-10h24v10c20 4 28 30 8 46z" />
        <path d="M26 40h32M20 70q22 8 44 0" fill="none" />
        <path d="M84 96l-4-34h40l-4 34zM76 62h48" />
        <path d="M100 62v-8" />
        <path d="M140 96c-12-10-8-28 6-30v-8h20v8c14 2 18 20 6 30z" />
        <path d="M144 58h24" fill="none" />
      </g>
    </g>
  );
}

export function Doorway({ x, y }: Place) {
  const leaves = [8, 34, 60, 86, 112, 138, 164];
  return (
    <g transform={`translate(${x} ${y}) scale(1 1.085)`} {...outline}>
      <path d="M0 0h196v356H0z" fill={paint.teak} />
      <path d="M20 20h156v336H20z" fill="#F3D9A8" />
      <path d="M20 300h156v56H20z" fill="#B8553A" strokeWidth="2" />
      <path d="M8 10h180M10 24v320M186 24v320" fill="none" stroke={paint.teakDark} strokeWidth="2" />
      <path d="M4 22q94 26 188 0" fill="none" stroke={paint.leafDark} />
      {leaves.map((left, i) => (
        <path
          key={left}
          d={`M${left + 12} ${27 + (3 - Math.abs(3 - i)) * 3}q10 16 0 34q-10-18 0-34z`}
          fill={i % 2 ? paint.turmeric : paint.leaf}
          strokeWidth="2"
        />
      ))}
    </g>
  );
}

/** A standing brass lamp. The base rests at y = 0. */
export function Lamp({ x, y }: Place) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <radialGradient id="glow">
        <stop stopColor="#F8C550" stopOpacity=".6" />
        <stop offset="1" stopColor="#F8C550" stopOpacity="0" />
      </radialGradient>
      <circle cy="-136" r="95" fill="url(#glow)" />
      <g {...outline} fill={paint.brass}>
        <path d="M-34 0q2-14 18-16h32q16 2 18 16z" />
        <path d="M-7-16q4-20-3-34q8-6 4-24q6-8 2-32h8q-4 24 2 32q-4 18 4 24q-7 14-3 34z" />
        <path d="M-40-112q0 18 40 18t40-18q-16 5-40 5t-40-5z" />
        <path d="M0-116q-9-10 0-26q9 16 0 26z" />
      </g>
      {[-32, 32].map((side, i) => (
        <path
          key={side}
          className="art-flame"
          d={`M${side}-114q-9-8 0-26q9 18 0 26z`}
          fill="#F39A2B"
          stroke="#C4581B"
          strokeWidth="2"
          style={{ animationDuration: `${1.7 + i * 0.3}s` }}
        />
      ))}
    </g>
  );
}

/** Seen at a low angle, so it is squashed onto the floor. */
export function Kolam({ x, y, scale = 1 }: Place & { scale?: number }) {
  const petals = [0, 45, 90, 135, 180, 225, 270, 315];
  return (
    <g
      transform={`translate(${x} ${y}) scale(${scale} ${scale * 0.34})`}
      fill="none"
      stroke="#FFF3DC"
      strokeWidth="4"
      strokeLinecap="round"
    >
      {petals.map((turn) => (
        <g key={turn} transform={`rotate(${turn})`}>
          <path d="M0-14q30-40 0-78q-30 38 0 78z" />
          <path d="M0-92q46-8 65 27" />
          <path d="M0-52h.1M0-108h.1M22-34h.1" strokeWidth="9" />
        </g>
      ))}
    </g>
  );
}

export function Mat({ x, y }: Place) {
  return (
    <g transform={`translate(${x} ${y})`} {...outline}>
      <path d="M-128-22h248l24 48h-296z" fill="#DDB56C" />
      <path d="M-134-12h258M-146 14h284" stroke={paint.maroon} strokeWidth="5" />
      <path d="M-139 1h271" stroke={paint.leafDark} strokeWidth="2" />
    </g>
  );
}

/** A tulsi pot. The base rests at y = 0. */
export function Plant({ x, y }: Place) {
  return (
    <g transform={`translate(${x} ${y})`} {...outline}>
      <path
        d="M0-62q-6-30-2-62M-1-84q-20-6-30-24M0-94q20-8 28-26"
        fill="none"
        stroke={paint.leafDark}
        strokeWidth="4"
      />
      <g fill={paint.leaf} strokeWidth="2">
        <path d="M-2-120q-18-12-10-32q20 8 10 32zM0-120q16-14 26-6q-6 16-26 6zM-31-106q-20 2-24-16q20-6 24 16zM28-118q4-20 24-18q0 20-24 18zM-28-100q-14 14-28 4q8-16 28-4zM26-112q18 4 16 20q-18 0-16-20zM-2-82q-18-2-26 14q18 8 26-14zM2-80q16-4 26 12q-18 10-26-12z" />
      </g>
      <path d="M-40-62h80l-6 18h-68z" fill={paint.coral} />
      <path d="M-33-44h66l-9 44h-48z" fill={paint.coral} />
      <path d="M-28-24q28 8 56 0" fill="none" stroke={paint.cream} />
    </g>
  );
}

export function Cat({ x, y }: Place) {
  return (
    <g transform={`translate(${x} ${y})`} {...outline} fill="#E8A75C">
      <path d="M-50 0c-8-34 24-46 50-42c34 2 50 22 44 42q-6 6-20 4h-60q-10 0-14-4z" />
      <path d="M44-2c14 8 4 18-14 14q-26-4-44-2" fill="none" stroke={INK} strokeWidth="14" />
      <path d="M44-2c14 8 4 18-14 14q-26-4-44-2" fill="none" stroke="#E8A75C" strokeWidth="8" />
      <path d="M-62-18l-4-22 14 8q8-3 16 0l14-8-4 22q4 22-18 22t-18-22z" />
      <path d="M-54-14q4 4 8 0M-38-14q4 4 8 0M-44-6h4M6-40l-3 12M20-37l-3 12" fill="none" strokeWidth="2.400" />
    </g>
  );
}
