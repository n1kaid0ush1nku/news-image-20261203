// "The World in One Picture" -- entry program for make.fun's
// "Sum up 3 December's world news in one image" bounty (Node 22, stdlib only).
//
// The picture is entry.png beside this file: a newspaper front page for
// Thursday 3 December 2026, drawn by render_poster.py from that day's reports.
// This program copies it into the output directory as entry.png, then measures
// the copy against the competition gate -- a whole PNG or JPEG, at most
// 1 MiB and at most 1024 by 1024 pixels -- and prints anything it fails on
// stderr, so a bad picture is visible on a local run before it is submitted.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

type Dims = { width: number; height: number };

function startsWith(buf: Buffer, magic: number[]): boolean {
  return magic.every((byte, i) => buf[i] === byte);
}

function pngDims(buf: Buffer): Dims | null {
  if (!startsWith(buf, PNG_MAGIC) || buf.length < 24) return null;
  if (buf.toString('latin1', 12, 16) !== 'IHDR') return null;
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

function jpegDims(buf: Buffer): Dims | null {
  if (buf.length < 3 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  let pos = 2;
  while (pos + 9 <= buf.length) {
    if (buf[pos] !== 0xff) return null;
    const marker = buf[pos + 1]!;
    if (marker === 0xd9 || marker === 0xda) return null;
    if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) {
      pos += 2;
      continue;
    }
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: buf.readUInt16BE(pos + 7), height: buf.readUInt16BE(pos + 5) };
    }
    pos += 2 + buf.readUInt16BE(pos + 2);
  }
  return null;
}

const CRC = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c;
  }
  return table;
})();

function crc32(buf: Buffer, from: number, to: number): number {
  let c = 0xffffffff;
  for (let i = from; i < to; i++) c = (CRC[(c ^ buf[i]!) & 0xff]! ^ (c >>> 8)) >>> 0;
  return (c ^ 0xffffffff) >>> 0;
}

/** The first thing wrong with a PNG's chunk chain, or null when it is whole. */
function pngFault(buf: Buffer): string | null {
  let pos = 8;
  let ended = false;
  while (pos < buf.length) {
    if (pos + 12 > buf.length) return 'a chunk header runs past the end of the file';
    const len = buf.readUInt32BE(pos);
    const type = buf.toString('latin1', pos + 4, pos + 8);
    if (pos + 12 + len > buf.length) return `chunk ${type} runs past the end of the file`;
    if (crc32(buf, pos + 4, pos + 8 + len) !== buf.readUInt32BE(pos + 8 + len)) {
      return `chunk ${type} fails its checksum`;
    }
    if (type === 'IEND') ended = true;
    pos += 12 + len;
  }
  if (pos !== buf.length) return 'bytes follow the last chunk';
  return ended ? null : 'no IEND chunk at the end';
}

/** The first thing wrong with a JPEG, or null when it ends at its EOI marker. */
function jpegFault(buf: Buffer): string | null {
  return buf.length >= 2 && buf[buf.length - 2] === 0xff && buf[buf.length - 1] === 0xd9
    ? null
    : 'no JPEG end-of-image marker at the end';
}

/** Every gate limit the picture breaks, as short human-readable notes. */
function gateFaults(buf: Buffer): string[] {
  const faults: string[] = [];
  if (buf.length > MAX_BYTES) {
    faults.push(`${buf.length} bytes, over the ${MAX_BYTES}-byte cap`);
  }
  const dims = pngDims(buf) ?? jpegDims(buf);
  if (dims === null) {
    faults.push('not a PNG or a JPEG by its first bytes');
    return faults;
  }
  if (dims.width > MAX_SIDE || dims.height > MAX_SIDE) {
    faults.push(`${dims.width}x${dims.height} pixels, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
  }
  const fault = startsWith(buf, PNG_MAGIC) ? pngFault(buf) : jpegFault(buf);
  if (fault !== null) faults.push(fault);
  return faults;
}

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const destPath = join(outDir, 'entry.png');
mkdirSync(outDir, { recursive: true });
copyFileSync(sourcePath, destPath);

// Check the bytes that were actually written, not the source we read from.
for (const fault of gateFaults(readFileSync(destPath))) {
  console.error(`entry.png: ${fault}`);
}
