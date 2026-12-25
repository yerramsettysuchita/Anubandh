"use client";

import { domAnimation, LazyMotion } from "motion/react";
import { useEffect, useState } from "react";
import { Grandfather, Grandmother } from "./Elders";
import { Cat, Doorway, Kolam, Lamp, Mat, Plant, Shelf, Window } from "./home";
import { outline, paint, type Pose } from "./ink";
import { Child, Father } from "./Young";

/** One small story: he tells it, they laugh, the child asks for more. */
const STORY: { him: Pose; her: Pose; child: Pose; father: Pose }[] = [
  { him: "speaking", her: "listening", child: "listening", father: "idle" },
  { him: "laughing", her: "laughing", child: "laughing", father: "laughing" },
  { him: "listening", her: "idle", child: "speaking", father: "listening" },
  { him: "idle", her: "speaking", child: "waving", father: "idle" },
];

/** Things reach past the 1200-wide view on purpose, so any screen width is filled. */
export function HomeScene({ label }: { label: string }) {
  const [playing, setPlaying] = useState(true);
  const [beat, setBeat] = useState(0);

  useEffect(() => {
    if (!playing || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = setInterval(() => setBeat((b) => (b + 1) % STORY.length), 3200);
    return () => clearInterval(timer);
  }, [playing]);

  const now = STORY[beat];
  return (
    <LazyMotion features={domAnimation} strict>
        <svg
          role="img"
          aria-label={label}
          data-paused={!playing}
          viewBox="0 0 1200 640"
          className="absolute bottom-20 left-1/2 h-[min(100%,112vw)] md:bottom-0 md:h-full -translate-x-1/2 overflow-visible"
        >
          <path d="M-1400 470h4000v400h-4000z" fill={paint.floor} />
          <path d="M-1400 456h4000v14h-4000z" fill={paint.teakDark} />
          <path
            d="M-1400 520h4000M-1400 590h4000"
            stroke="#8F3722"
            strokeWidth="2"
          />
          <path d="M-1400 0h4000v20h-4000z" fill={paint.teak} {...outline} />
          <Window x={130} y={92} />
          <Shelf x={-210} y={150} />
          <Doorway x={912} y={84} />
          <Shelf x={1170} y={150} />
          <Kolam x={640} y={574} scale={0.95} />
          <g transform="translate(1010 120) scale(.93)">
            <Father pose={now.father} tray />
          </g>
          <Plant x={872} y={512} />
          <Lamp x={232} y={530} />
          <g className="art-swing">
            <g fill="none" strokeLinecap="round">
              <path d="M446 20v392M774 20v392" stroke={paint.teakDark} strokeWidth="9" />
              <path d="M446 20v392M774 20v392" stroke={paint.brass} strokeWidth="5" strokeDasharray="9 7" />
            </g>
            <path d="M424 402h372v20H424z" fill={paint.teak} {...outline} />
            <g transform="translate(532 172) scale(-.98 .98)">
              <Grandfather pose={now.him} />
            </g>
            <g transform="translate(690 172) scale(.98)">
              <Grandmother pose={now.her} />
            </g>
          </g>
          <Mat x={416} y={594} />
          <g transform="translate(416 404)">
            <Child pose={now.child} />
          </g>
          <Cat x={806} y={590} />
        </svg>
          <button
            type="button"
            onClick={() => setPlaying((p) => !p)}
            className="motion-reduce:hidden absolute right-4 bottom-4 min-h-12 rounded-full border border-control bg-ground px-5 font-medium text-ink"
          >
            {playing ? "Pause animation" : "Play animation"}
          </button>
    </LazyMotion>
  );
}
