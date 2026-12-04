// Writes this entry's picture of Thursday 3 December 2026's world news to /output/entry.png (Node 22, standard
// library only, no network). The picture is entry.png beside this file, rendered ahead of time by render/build.py;
// the program copies its bytes unchanged, so every run writes the same file.
//
// Local run, with MAKEFUN_OUTPUT_DIR standing in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const LIMITS = { bytes: 1_048_576, width: 1024, height: 1024 };

const picture = readFileSync(new URL('./entry.png', import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
// The grader provides /output; a local run may name a directory that does not exist yet.
mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, 'entry.png'), picture);

// The gate refuses a picture past its limits; report that here so a local run shows it before submitting.
for (const problem of gateProblems(picture)) console.error(`entry.png: ${problem}`);

/** Each gate limit the PNG in `b` breaks, as one sentence; empty when it is a PNG within every limit. */
function gateProblems(b: Buffer): string[] {
  const signature = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length < 24 || !signature.every((v, i) => b[i] === v) || b.toString('latin1', 12, 16) !== 'IHDR') {
    return ['is not a PNG with an IHDR header'];
  }
  const problems: string[] = [];
  const width = b.readUInt32BE(16);
  const height = b.readUInt32BE(20);
  if (b.length > LIMITS.bytes) problems.push(`is ${b.length} bytes, over the ${LIMITS.bytes}-byte cap`);
  if (width > LIMITS.width || height > LIMITS.height) problems.push(`is ${width}x${height}, over ${LIMITS.width}x${LIMITS.height}`);
  if (b.toString('latin1', b.length - 8, b.length - 4) !== 'IEND') problems.push('does not end with an IEND chunk');
  return problems;
}
