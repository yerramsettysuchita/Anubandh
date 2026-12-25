export default function Home() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-2xl flex-col justify-center gap-4 px-6">
      <h1 className="font-display text-5xl font-semibold">Anubandh</h1>
      <p className="text-xl text-ink-muted">Helping families talk across generations.</p>
      <p className="text-ink-muted">
        Powered by{" "}
        <a className="text-accent underline underline-offset-4" href="https://www.sarvam.ai">
          Sarvam AI
        </a>
      </p>
    </main>
  );
}
