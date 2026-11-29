// News Image — Sunday 29 November 2026.
//
// The entry is a single picture of one day's world news: entry.png, drawn
// beforehand by tools/render.py from the verified story file in tools/.
// This program's whole job is to place that picture at /output/entry.png,
// byte for byte, so the two grader runs produce identical bytes.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, statSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const source = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

copyFileSync(source, join(outDir, 'entry.png'));

// A courtesy self-check against the gate's published limits (1 MiB, 1024x1024,
// PNG or JPEG by first bytes). The gate re-checks the file itself; this only
// makes a local run show a problem before submission does.
const bytes = readFileSync(source);
const { size } = statSync(source);
const isPng =
  bytes.length > 24 &&
  bytes.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]));
const isJpeg = bytes.length > 3 && bytes[0] === 0xff && bytes[1] === 0xd8 && bytes[2] === 0xff;
if (isPng) {
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (size > 1048576) console.error(`entry.png is ${size} bytes, over the 1048576 cap`);
  if (width > 1024 || height > 1024) console.error(`entry.png is ${width}x${height}, over 1024x1024`);
} else if (!isJpeg) {
  console.error('entry.png is neither a PNG nor a JPEG by its first bytes');
}
