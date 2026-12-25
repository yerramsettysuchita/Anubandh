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
