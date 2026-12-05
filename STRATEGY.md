# STRATEGY — Draw the Cutest Puppy

## Concept
A golden puppy sitting in a woven basket on a warm rug, looking straight at
the viewer: oversized round head, long floppy ears, huge glossy eyes with
double highlights, pink nose, "w" smile with a little tongue peeking out,
blush cheeks, whiskers, and two tiny cream paws draped over the basket rim.
A red ball and a small bone sit on the rug beside the basket; soft pink
hearts float in a sunny cream-to-peach room. No text anywhere in the image.
The whole scene is built for first-glance "aww": the face fills the upper
two-thirds, the eyes are the single biggest dark shapes, and everything is
warm gold / cream / terracotta.

## Drawing approach
Pure Python stdlib, no PIL, no network, no time, no unseeded random.
Hand-rolled rasterizer at 2x supersampling (2048×2048 buffer, averaged down
to 1024×1024) with a hand-written PNG encoder (zlib + struct): filled
ellipses, scanline polygons, thick disc-chain lines and arcs, alpha blending
for glow / blush / cheek fluff. Draw order: gradient background → sun glow
→ hearts → rug → ball → bone → basket body/weave/rim → floppy ears →
head + tuft + cheek fluff → muzzle + blush → eyes → nose → smile + tongue →
whiskers → paws over the rim. Fully deterministic — two runs produce
byte-identical output.

## Revision notes (render-viewed, in session)
- **v1** (sha `ab9d5da0…`, 28,792 bytes): face already cute — big glossy
  eyes, blush, tongue all read well. Problems: floppy ears were almost
  invisible (thin triangles hidden behind the head); the basket read as a
  tall barrel and its rim as a flat table; the ball and the bone were both
  half-hidden behind the basket, reading as blobs; rug fringe dashes floated
  detached mid-air like stray marks.
- **v2** (sha `efe76045…`, 30,197 bytes): ears redrawn as long droopy flaps
  bulging clear of the head silhouette — now clearly a floppy-eared puppy.
  Basket shortened and widened with a deeper rim opening; ball moved to
  (884, 896) and bone to (96–192, 918), both fully clear of the basket and
  reading as themselves; fringe dashes removed; paws lowered to drape over
  the new rim. Face unchanged — it was already the strongest part.
- **v3** (sha `8f400344…`, 30,344 bytes): tried rounding the ear tips with
  extra discs — it backfired, the discs read as odd bumps/curls (like
  little pigtails) at the ear bottoms. Reverted the same turn.
- **Final**: v2 geometry restored exactly — re-run reproduces v2's sha
  `efe76045…` byte-for-byte, confirming the revert.

## Determinism proof
Two consecutive runs of `python3 main.py`, each copied immediately to a
unique /tmp file (shared /output path is not compared across commands):
- run 1: `efe760458b405a2b54b5eb54bb6d79aa1f1ac2166fdc23bbd1c9f4ceec331b27`
- run 2: `efe760458b405a2b54b5eb54bb6d79aa1f1ac2166fdc23bbd1c9f4ceec331b27`
Byte-identical (`cmp` clean). PNG 1024×1024, 30,197 bytes (≤ 1 MiB gate).
