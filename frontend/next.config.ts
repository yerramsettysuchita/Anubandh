import type { NextConfig } from "next";

// STATIC_SITE=1 writes plain files to out/, so our own server can serve the pages too.
// Static export doesn't support Cache Components yet:
// https://nextjs.org/docs/app/guides/static-exports#with-cache-components
const isStatic = Boolean(process.env.STATIC_SITE);

const nextConfig: NextConfig = {
  output: isStatic ? "export" : undefined,
  trailingSlash: isStatic,
  cacheComponents: !isStatic,
  partialPrefetching: !isStatic,
  // The browser talks only to our own address, so the sign-in cookie stays first-party.
  rewrites: isStatic
    ? undefined
    : async () => [
        {
          source: "/api/:path*",
          destination: `${process.env.API_ORIGIN ?? "http://localhost:8787"}/api/:path*`,
        },
      ],
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
