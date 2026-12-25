"use client";

import {
  Arm,
  adultReach,
  type CharacterProps,
  Head,
  outline,
  paint,
  type Pose,
  type Reach,
} from "./ink";

const SKIN_FATHER = "#B5764B";
const SKIN_CHILD = "#CB9065";

/** Standing. Feet rest at y = 376. */
export function Father({ pose = "idle", act, tray = false }: CharacterProps & { tray?: boolean }) {
  const [left, right] = tray
    ? [
        { elbow: [-80, 172], hand: [-34, 176] } as Reach,
        { elbow: [80, 172], hand: [34, 176] } as Reach,
      ]
    : (act?.reach ?? adultReach[pose]);
  const kurta = paint.peacock;
  return (
    <g>
      <g {...outline}>
        <path d="M-38 366q-8 12 10 12h22v-12zM38 366q8 12-10 12H6v-12z" fill={paint.teakDark} />
        <path d="M-42 260l4 108h32l6-90l6 90h32l4-108z" fill={paint.cream} />
        <path d="M-13 78v22q13 10 26 0V78z" fill={SKIN_FATHER} />
        <path d="M-22 95q-31 4-35 28l6 70-7 88q58 12 116 0l-7-88 6-70q-4-24-35-28q-22 18-44 0z" fill={kurta} />
        <path d="M-6 107v46h12v-46" fill={paint.cream} />
        <path d="M-40 278l3-44M40 278l-3-44" fill="none" opacity=".5" />
      </g>
      <Arm shoulder={[-46, 121]} reach={left} skin={SKIN_FATHER} sleeve={kurta} cover={0.6} />
      <Arm shoulder={[46, 121]} reach={right} skin={SKIN_FATHER} sleeve={kurta} cover={0.6} />
      {tray && (
        <g {...outline}>
          {[-24, 0, 24].map((x) => (
            <g key={x}>
              <path d={`M${x - 9} 150l3 28h12l3-28z`} fill="#D8DADB" />
              <ellipse cx={x} cy="150" rx="9" ry="3" fill="#7A4A2B" strokeWidth="2" />
            </g>
          ))}
          <path d="M-52 176q52 12 104 0l-5 10q-47 10-94 0z" fill={paint.brass} />
        </g>
      )}
      <Head at={[0, 48]} pose={pose} act={act} skin={SKIN_FATHER}>
        <path
          d="M-34 6c0 24 15 35 34 35S34 30 34 6c-3 7-8 9-13 7c-6-6-14-7-21-4c-7-3-15-2-21 4c-5 2-10 0-13-7zM-10 17q10-4 20 0q-2 9-10 9t-10-9z"
          fill={paint.hair}
          fillRule="evenodd"
        />
        {pose === "idle" || pose === "listening" ? (
          <path d="M-8 17q8 6 16 0" fill="none" {...outline} stroke="#7A2A22" />
        ) : (
          <path d="M-9 16q9 3 18 0q-1 9-9 9t-9-9z" fill="#FFF8EC" />
        )}
        <path
          d="M-36-2c-6-32 10-46 38-45c26 0 40 16 34 45c-3-12-6-18-12-22c-16 4-32 2-42-5c-6 6-14 14-18 27z"
          fill={paint.hair}
          {...outline}
        />
      </Head>
    </g>
  );
}

export const childReach: Record<Pose, [Reach, Reach]> = {
  idle: [
    { elbow: [-58, 146], hand: [-26, 158] },
    { elbow: [58, 146], hand: [26, 158] },
  ],
  listening: [
    { elbow: [-60, 148], hand: [-16, 92] },
    { elbow: [60, 148], hand: [16, 92] },
  ],
  speaking: [
    { elbow: [-58, 146], hand: [-26, 158] },
    { elbow: [68, 150], hand: [72, 92] },
  ],
  laughing: [
    { elbow: [-66, 140], hand: [-14, 128] },
    { elbow: [66, 140], hand: [14, 128] },
  ],
  waving: [
    { elbow: [-58, 146], hand: [-26, 158] },
    { elbow: [74, 116], hand: [64, 42] },
  ],
};

/** Sitting cross-legged. The floor is at y = 196. */
export function Child({ pose = "idle", act }: CharacterProps) {
  const [left, right] = act?.reach ?? childReach[pose];
  return (
    <g>
      <g {...outline}>
        <path d="M-20 184q-2 12 14 12h12l-4-14zM20 184q2 12-14 12H-6l4-14z" fill={SKIN_CHILD} />
        <path d="M-28 146c-34 4-52 26-46 42q30 10 74 4q44 6 74-4c6-16-12-38-46-42z" fill={paint.turmeric} />
        <path d="M-74 180q32 10 74 4q42 6 74-4v8q-30 10-74 4q-44 6-74-4z" fill={paint.peacock} />
        <path d="M-10 77v12q10 8 20 0V77z" fill={SKIN_CHILD} />
        <path d="M-17 87q-20 3-22 20l7 46q32 7 64 0l7-46q-2-17-22-20q-17 13-34 0z" fill={paint.coral} />
      </g>
      <Head
        at={[0, 46]}
        pose={pose}
        act={act}
        skin={SKIN_CHILD}
        tilt={8}
        back={
          <g {...outline} fill={paint.hair}>
            <path d="M-32 6c-14 10-20 34-12 52c8 2 14-2 14-8c-2-14 2-26 8-36zM32 6c14 10 20 34 12 52c-8 2-14-2-14-8c2-14-2-26-8-36z" />
            <path d="M-38 50l-14-3 2 16 12-7 10 8 2-15zM38 50l14-3-2 16-12-7-10 8-2-15z" fill={paint.maroon} />
          </g>
        }
      >
        <path
          d="M-36 6c-7-34 10-51 36-51S43-28 36 6c-3-14-8-24-16-29C8-20-8-20-20-23c-8 5-13 15-16 29z"
          fill={paint.hair}
          {...outline}
        />
        <path d="M0-44v20" stroke={SKIN_CHILD} strokeWidth="2" />
        <circle cy="-15" r="2.400" fill="#B3261E" />
      </Head>
      <Arm shoulder={[-32, 104]} reach={left} skin={SKIN_CHILD} sleeve={paint.coral} width={14} />
      <Arm shoulder={[32, 104]} reach={right} skin={SKIN_CHILD} sleeve={paint.coral} width={14} />
    </g>
  );
}
