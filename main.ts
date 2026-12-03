// COPPER EDITION - news-image-20261124, round 4.
// Entry program: copies the pre-rendered entry.png into the output
// directory. Node 22, standard library only, no network, no rendering
// at grade time. The image is already baked; this file only moves it.

import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync } from "node:fs";
import { join } from "node:path";

const SOURCE = new URL("./entry.png", import.meta.url);
const DEST_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
const DEST = join(DEST_DIR, "entry.png");

// The PNG magic bytes every valid PNG starts with, plus the IEND
// trailer every complete PNG ends with. We refuse to ship a broken file.
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const IEND_TAIL = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);

function fail(message: string): never {
  throw new Error(`entry check failed: ${message}`);
}

const bytes = readFileSync(SOURCE);
if (bytes.length < PNG_MAGIC.length + IEND_TAIL.length) fail("file too short to be a PNG");
if (!bytes.subarray(0, PNG_MAGIC.length).equals(PNG_MAGIC)) fail("missing PNG signature");
if (!bytes.subarray(bytes.length - IEND_TAIL.length).equals(IEND_TAIL)) fail("missing IEND trailer");
if (bytes.length > 1048576) fail(`image is ${bytes.length} bytes, over the 1 MiB cap`);

// Prepare the output directory: make it if needed, then empty its
// contents only - the directory itself is never removed, because the
// grader owns it and only its contents are writable to us.
mkdirSync(DEST_DIR, { recursive: true });
for (const name of readdirSync(DEST_DIR)) {
  const target = join(DEST_DIR, name);
  rmSync(target, { recursive: true, force: true });
}

copyFileSync(SOURCE, DEST);

// Prove the copy landed intact before we exit.
const landed = statSync(DEST);
if (landed.size !== bytes.length) fail("copied size does not match the source");
const again = readFileSync(DEST);
if (!again.equals(bytes)) fail("copied bytes do not match the source");
console.log(`copied entry.png (${bytes.length} bytes) to ${DEST}`);
