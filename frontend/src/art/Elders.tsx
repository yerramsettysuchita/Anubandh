"use client";

import { Arm, adultReach, type CharacterProps, Head, outline, paint } from "./ink";

const SKIN_HER = "#C68A5F";
const SKIN_HIM = "#B87A50";

/** Seated. Feet rest at y = 330; the seat is at y = 236. */
export function Grandmother({ pose = "idle", act, held }: CharacterProps) {
  const [left, right] = act?.reach ?? adultReach[pose];
  const border = paint.turmeric;
  const rightArm = (
    <Arm shoulder={[46, 122]} reach={right} skin={SKIN_HER} sleeve={paint.leaf} cover={0.36} bangles={paint.brass} />
  );
  return (
    <g>
      <g {...outline}>
        <path d="M-34 318q-3 14 14 14h14v-14zM34 318q3 14-14 14H6v-14z" fill={SKIN_HER} />
        <path
          d="M-54 196c-14 4-16 22-14 36l12 90q56 8 112 0l12-90c2-14 0-32-14-36z"
          fill={paint.leaf}
        />
        <path d="M-57 309q57 9 114 0l-2 13q-55 8-110 0z" fill={border} />
        <path d="M-62 246q26-24 56-2M62 246q-26-24-56-2" fill="none" />
        <path d="M-34 250l-6 56M-2 246l1 62M34 250l6 56" fill="none" opacity=".4" />
        <path d="M-12 78v22q12 10 24 0V78z" fill={SKIN_HER} />
        <path d="M-24 97q-28 4-31 26l5 80h100l5-80q-3-22-31-26q-24 20-48 0z" fill={paint.maroon} />
      </g>
      <Arm shoulder={[-45, 120]} reach={left} skin={SKIN_HER} sleeve={paint.maroon} cover={0.36} bangles={paint.brass} />
      <g {...outline}>
        <path
          d="M22 96q30 2 35 28l3 34q-26 40-112 48q-3-22 2-34q52-26 72-76z"
          fill={paint.leaf}
        />
        <path d="M22 96q-20 50-72 76l-2 12q60-26 86-87z" fill={border} />
      </g>
      {!held && rightArm}
      <Head
        at={[0, 48]}
        pose={pose}
        act={act}
        skin={SKIN_HER}
        brow="#8D8178"
        back={
          <g {...outline}>
            <circle cx="27" cy="-30" r="17" fill={paint.silver} />
            <path
              d="M12-40a6 6 0 0 1 10-7a6 6 0 0 1 12-1a6 6 0 0 1 10 6a6 6 0 0 1 3 10"
              fill="#FFFDF6"
              strokeWidth="2"
            />
          </g>
        }
      >
        <path
          d="M-36 2c-5-32 12-46 36-46S41-30 36 2c-3-16-14-25-36-33C-22-23-33-14-36 2z"
          fill={paint.silver}
          {...outline}
        />
        <circle cy="-19" r="3.6" fill="#B3261E" />
        <g fill="none" stroke={paint.teakDark} strokeWidth="2.4">
          <circle cx="-13" cy="-3" r="10.5" />
          <circle cx="13" cy="-3" r="10.5" />
          <path d="M-2.500-4q2.500-3 5 0M-23.500-5l-10-3M23.500-5l10-3" />
        </g>
        <circle cx="-36" cy="16" r="3.600" fill={paint.brass} stroke={paint.teakDark} strokeWidth="1.500" />
        <circle cx="36" cy="16" r="3.600" fill={paint.brass} stroke={paint.teakDark} strokeWidth="1.500" />
      </Head>
      {held}
      {held && rightArm}
    </g>
  );
}

export function Grandfather({ pose = "idle", act }: CharacterProps) {
  const [left, right] = act?.reach ?? adultReach[pose];
  const shirt = paint.turmeric;
  return (
    <g>
      <g {...outline}>
        <path d="M-36 318q-4 14 14 14h16v-14zM36 318q4 14-14 14H6v-14z" fill={SKIN_HIM} />
        <path
          d="M-54 194c-15 4-17 24-15 38l13 88q56 9 112 0l13-88c2-14 0-34-15-38z"
          fill={paint.cream}
        />
        <path d="M-57 308q57 9 114 0l-2 12q-55 8-110 0z" fill={paint.leafDark} />
        <path d="M-62 246q26-24 56-2M62 246q-26-24-56-2" fill="none" />
        <path d="M14 240q-4 40-26 70l30 2q10-34 8-70z" fill={paint.cream} />
        <path d="M-14 302l32 2-1 12-26-1z" fill={paint.leafDark} strokeWidth="2" />
        <path d="M-38 254l-4 46M42 254l3 46" fill="none" opacity=".35" />
        <path d="M-13 78v22q13 10 26 0V78z" fill={SKIN_HIM} />
        <path d="M-22 95q-31 4-35 28l5 84q52 9 104 0l5-84q-4-24-35-28L0 118z" fill={shirt} />
        <path d="M0 118v88" fill="none" />
        <path d="M-22 95L0 118l-14 10-14-28zM22 95L0 118l14 10 14-28z" fill={shirt} />
        <path d="M7 140h.1M7 160h.1M7 180h.1" strokeWidth="5" />
      </g>
      <Arm shoulder={[-46, 121]} reach={left} skin={SKIN_HIM} sleeve={shirt} />
      <g {...outline}>
        <path d="M27 95q22 0 30 16l-6 86q-12 6-24 1q6-60-8-98z" fill={paint.cream} />
        <path d="M27 184q12 4 25 0l-1 13q-12 6-24 1z" fill={paint.leafDark} />
      </g>
      <Arm shoulder={[48, 122]} reach={right} skin={SKIN_HIM} sleeve={shirt} />
      <Head at={[0, 48]} pose={pose} act={act} skin={SKIN_HIM} brow="#EFE8DC">
        <g {...outline}>
          <path d="M-32-20c-10 4-12 22-5 30c5-6 5-14 6-20zM32-20c10 4 12 22 5 30c-5-6-5-14-6-20z" fill="#EFE8DC" />
          <path d="M0 8c-6-3-17-1-21 8c8 3 16 1 21-3c5 4 13 6 21 3c-4-9-15-11-21-8z" fill="#EFE8DC" />
        </g>
        <path d="M-12-27q12-4 24 0M-9-21q9-3 18 0" stroke={paint.teak} strokeWidth="2" fill="none" opacity=".55" />
      </Head>
    </g>
  );
}
