"use client";

import * as m from "motion/react-m";
import type { ReactNode } from "react";

/** One outline for every drawing, so all the art belongs together. */
export const INK = "#4A2A1C";
export const LINE = 3;

export const paint = {
  cream: "#FFF6E4",
  floor: "#A8432B",
  teak: "#8A5733",
  teakDark: "#6B4026",
  turmeric: "#E2A52B",
  peacock: "#1B7286",
  leaf: "#5C8A45",
  leafDark: "#3E6632",
  brass: "#D3A544",
  brassDark: "#B98A2F",
  coral: "#D9694A",
  maroon: "#8C2F33",
  silver: "#DCD6CC",
  hair: "#33221C",
  sky: "#CFE6E4",
};

export type Pose = "idle" | "listening" | "speaking" | "laughing" | "waving";
export const POSES: Pose[] = ["idle", "listening", "speaking", "laughing", "waving"];
type Point = [number, number];
export type Reach = { elbow: Point; hand: Point };
/** Exact settings that replace the pose's own, for drawing one frame at a time. */
export type Act = { reach?: [Reach, Reach]; lean?: number; mouth?: Pose; worried?: boolean };
export type CharacterProps = {
  pose?: Pose;
  act?: Act;
  /** Something in the raised hand, drawn between the face and the fingers. */
  held?: ReactNode;
};

const settle = { type: "spring", stiffness: 120, damping: 17 } as const;

export const outline = {
  stroke: INK,
  strokeWidth: LINE,
  strokeLinejoin: "round",
  strokeLinecap: "round",
} as const;

const mid = (a: Point, b: Point, t: number): Point => [
  a[0] + (b[0] - a[0]) * t,
  a[1] + (b[1] - a[1]) * t,
];
const curve = (a: Point, b: Point, c: Point) =>
  `M${a.map(Math.round)} Q${b.map(Math.round)} ${c.map(Math.round)}`;

/** An arm: a curved limb with a sleeve over the first part and a simple hand. */
export function Arm({
  shoulder,
  reach,
  skin,
  sleeve,
  cover = 0.45,
  width = 17,
  bangles,
}: {
  shoulder: Point;
  reach: Reach;
  skin: string;
  sleeve: string;
  cover?: number;
  width?: number;
  bangles?: string;
}) {
  const { elbow, hand } = reach;
  const whole = curve(shoulder, elbow, hand);
  const a = mid(shoulder, elbow, cover);
  const b = mid(elbow, hand, cover);
  const sleeved = curve(shoulder, a, mid(a, b, cover));
  const angle = (Math.atan2(hand[1] - elbow[1], hand[0] - elbow[0]) * 180) / Math.PI - 90;
  const limb = (d: string, color: string, size: number) => (
    <m.path
      initial={false}
      animate={{ d }}
      transition={settle}
      fill="none"
      stroke={color}
      strokeWidth={size}
      strokeLinecap="round"
    />
  );
  return (
    <g>
      {limb(whole, INK, width + LINE * 2)}
      <m.g
        initial={false}
        animate={{ x: hand[0], y: hand[1], rotate: angle }}
        transition={settle}
        style={{ originX: "0px", originY: "0px", transformBox: "view-box" }}
      >
        <g fill={skin} {...outline} strokeWidth="2.6">
          <path d="M6-2c7-2 13 3 12 11-1 5-6 5-8 1" />
          <path d="M-8-6C-12 3-12 12-11 18q1 5 5 3q1 5 5 4q5 1 6-4q5 0 5-5C11 9 10 1 8-6z" />
          <path d="M-5 12l-1 8M0 13v10M5 12v8" fill="none" strokeWidth="2" />
        </g>
      </m.g>
      {limb(whole, skin, width)}
      {bangles && (
        <m.g
          initial={false}
          animate={{ x: hand[0], y: hand[1], rotate: angle }}
          transition={settle}
          style={{ originX: "0px", originY: "0px", transformBox: "view-box" }}
        >
          <path d="M-9-6h18M-9-11h18" stroke={bangles} strokeWidth="3.5" strokeLinecap="round" />
        </m.g>
      )}
      {limb(sleeved, INK, width + 4 + LINE * 2)}
      {limb(sleeved, sleeve, width + 4)}
    </g>
  );
}

const MOUTH: Record<Pose, ReactNode> = {
  idle: <path d="M-9 15q9 7 18 0" fill="none" />,
  waving: <path d="M-11 14q11 14 22 0z" fill="#7A2A22" />,
  listening: <path d="M-7 16q7 4 14 0" fill="none" />,
  speaking: <path d="M-8 14q8-4 16 0q-1 12-8 12t-8-12z" fill="#7A2A22" />,
  laughing: (
    <>
      <path d="M-14 11q14 3 28 0q-2 18-14 18t-14-18z" fill="#7A2A22" />
      <path d="M-11 13q11 2 22 0l-1 4q-10 2-20 0z" fill="#FFF8EC" stroke="none" />
    </>
  ),
};

/** A face centred on 0,0. Hair, glasses and so on go in as children, over the skin. */
export function Head({
  at,
  pose,
  skin,
  back,
  brow = INK,
  tilt = 5,
  act,
  children,
}: {
  at: Point;
  pose: Pose;
  skin: string;
  back?: ReactNode;
  brow?: string;
  tilt?: number;
  act?: Act;
  children?: ReactNode;
}) {
  const happy = pose === "laughing";
  const lean =
    act?.lean ?? (pose === "listening" ? tilt : pose === "laughing" ? -tilt : 0);
  return (
    <g transform={`translate(${at})`}>
      <m.g
        initial={false}
        animate={{ rotate: lean }}
        transition={settle}
        style={{ originX: "0px", originY: "36px", transformBox: "view-box" }}
      >
        {back}
        <g {...outline}>
          <path d="M-33 0c-9-3-10 13 1 13M33 0c9-3 10 13-1 13" fill={skin} />
          <path d="M-33-4C-33-30-18-39 0-39S33-30 33-4C33 20 17 37 0 37S-33 20-33-4z" fill={skin} />
        </g>
        <path
          d="M-24 9a5 4 0 1 0 10 0a5 4 0 1 0-10 0M14 9a5 4 0 1 0 10 0a5 4 0 1 0-10 0"
          fill="#D9694A"
          opacity=".35"
        />
        <g {...outline} strokeWidth="2.6">
          {happy ? (
            <path d="M-18-1q5-7 10 0M8-1q5-7 10 0" fill="none" />
          ) : (
            <g className="art-blink" fill={INK} stroke="none">
              <ellipse cx="-13" cy="-3" rx="3.2" ry="4.4" />
              <ellipse cx="13" cy="-3" rx="3.2" ry="4.4" />
            </g>
          )}
          <path
            d={act?.worried ? "M-20-12q6-7 13-7M7-19q7 0 13 7" : pose === "listening" ? "M-20-15q7-6 14-1M6-16q7-5 14 1" : "M-20-13q7-5 14-1M6-14q7-4 14 1"}
            fill="none"
            stroke={brow}
            strokeWidth="3.4"
          />
          <path d="M0-1q5 7-2 8" fill="none" />
          {act?.worried && act.mouth !== "speaking" ? <path d="M-8 18q8-6 16 0" fill="none" /> : MOUTH[act?.mouth ?? pose]}
        </g>
        {children}
      </m.g>
    </g>
  );
}

/** Left and right reach for each pose, in the shared adult proportions. */
export const adultReach: Record<Pose, [Reach, Reach]> = {
  idle: [
    { elbow: [-78, 176], hand: [-22, 196] },
    { elbow: [78, 176], hand: [22, 198] },
  ],
  listening: [
    { elbow: [-78, 176], hand: [-20, 198] },
    { elbow: [76, 178], hand: [6, 192] },
  ],
  speaking: [
    { elbow: [-78, 176], hand: [-22, 196] },
    { elbow: [84, 190], hand: [84, 118] },
  ],
  laughing: [
    { elbow: [-80, 172], hand: [-24, 198] },
    { elbow: [88, 176], hand: [16, 138] },
  ],
  waving: [
    { elbow: [-78, 176], hand: [-22, 196] },
    { elbow: [94, 150], hand: [80, 62] },
  ],
};
