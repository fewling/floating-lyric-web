// Mirrors Next.js 16 static-export segment RSC files (`__next.<seg>/__PAGE__.txt`)
// to the dot-separated path (`__next.<seg>.__PAGE__.txt`) requested by client-side
// <Link> prefetching on static hosts (Firebase Hosting & local preview), eliminating
// spurious HTTP 404 console errors while preserving instant SPA prefetching.
import { copyFile, readdir } from "node:fs/promises";
import path from "node:path";

const outDir = path.resolve("out");

async function mirrorSegmentRsc(dir) {
  const entries = await readdir(dir, { withFileTypes: true });
  let copied = 0;
  for (const entry of entries) {
    if (!entry.isDirectory()) continue;
    const full = path.join(dir, entry.name);
    if (entry.name.startsWith("__next.")) {
      const nestedPage = path.join(full, "__PAGE__.txt");
      const flatTarget = path.join(dir, `${entry.name}.__PAGE__.txt`);
      try {
        await copyFile(nestedPage, flatTarget);
        copied += 1;
      } catch {
        // Ignore __next.* directories that do not contain __PAGE__.txt.
      }
    } else {
      copied += await mirrorSegmentRsc(full);
    }
  }
  return copied;
}

const count = await mirrorSegmentRsc(outDir);
console.log(`Synced ${count} static-export RSC prefetch file(s).`);
