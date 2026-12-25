import { HomeScene } from "@/art/HomeScene";

export default function Home() {
  return (
    <main className="flex min-h-svh flex-col">
      <div className="mx-auto w-full max-w-6xl px-6 pt-10 pb-8 text-center md:pt-14">
        <h1 className="font-display text-5xl font-semibold tracking-tight text-action md:text-7xl">
          Anubandh
        </h1>
        <p className="mx-auto mt-4 max-w-xl text-xl text-ink md:text-2xl">
          Helping families talk across generations.
        </p>
        <p className="mx-auto mt-2 max-w-xl text-lg text-balance text-ink">
          For families whose grandparents and grandchildren no longer share a language.
        </p>
        <p className="mt-3 text-ink-muted">
          Powered by{" "}
          <a className="text-action underline underline-offset-4" href="https://www.sarvam.ai">
            Sarvam AI
          </a>
        </p>
      </div>
      <div className="relative min-h-[31rem] flex-1 overflow-hidden">
        <HomeScene label="A family at home. Grandparents sit on a wooden swing telling a story to a child on a mat, while a father brings coffee." />
      </div>
    </main>
  );
}
