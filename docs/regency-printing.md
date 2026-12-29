# Regency Method-3 envelopes

Select with `--regency` (no changes to private `config.toml` are required), or set
`layout = "regency"`. The existing pairs/separate layouts remain available.

Preview from the repository root:

```sh
.venv/bin/python btc_envelope_maker/btc_envelope_maker.py --regency --preview --config btc_envelope_maker/config.example.toml --out out
```

For real offline generation use your operator config and replace `--preview` with
`--count 1 --acknowledge-offline`. Disconnect networking first; never fund preview
addresses. One count means FOUR independent wallets, FOUR A4 envelope leaves,
and ONE A4 public companion leaf, not one physical leaf. Output retains restrictive
permissions, rollback cleanup, and the public-only ledger. Recovery words are
printed directly on each envelope's inward face, never on a separate insert.

For one group, `sheets.pdf` contains ten A4 portrait pages:

- 1/2: inside/back of envelope 1
- 3/4: inside/back of envelope 2
- 5/6: inside/back of envelope 3
- 7/8: inside/back of envelope 4
- 9: four public companion cards; each has address QR, serial lookup QR and explanation
- 10: the reverse of that companion leaf - the three-step BlueWallet guide

For N groups, pages 1 through 8N are duplex envelope pairs. Pages 8N+1 through 9N
are public companion leaves, each followed by its own guide back, printed
separately. Never send the whole SECRET PDF to an online print service, even if
only requesting its public pages.

Print envelope pages at ACTUAL SIZE / 100%, A4 portrait, duplex, FLIP ON LONG EDGE.
Do not use fit-to-page or booklet mode. Print companion pages separately, simplex.
First print a PUBLIC PREVIEW and physically fold it to check printer registration,
orientation, QR scanning, paper opacity and complete secret concealment. Software
checks cannot certify your printer, physical folds or resistance to opening.

With the secret face toward you, fold the left and right edges to the centre
(crease x=52.5 and 157.5 mm). Fold the bottom upward along the line 80 mm from the
bottom. Fold the top down along the line 189 mm from the bottom; its edge lands
at 81 mm, leaving 1 mm clearance. Tuck the flaps together, then seal their joint
on the flap side, opposite the address QR. The uncreased central panel is about
105 x 109 mm. Use opaque paper: wax is evidence of disturbance, not protection
against reading through thin paper or a guarantee of exclusive custody.

The back bears the address QR and this notice, with the URL on its own line:

هشدار: قبل از باز کردن سایت

https://bitposta.com

مطالعه شود

Public companions link to `https://bitposta.com/s/<serial>`. These are public
Bitcoin receiving addresses, not raw public keys. The secret is the BIP39 recovery
phrase (12 or 24 words), retaining the existing BIP84 derivation.

### Buyer logo on a corporate order

`--customer-logo path/to/logo.png` (or `customer_logo` in the config) prints the
buyer's own mark on a corporate run. Nothing changes without it.

A sealed envelope shows two outside faces: the panel back with the address QR, and
the blank back of the folded top flap. The buyer logo goes on that blank face, on
both the full-A4 and the card-sized layout. Physically that paper is the top-flap
band of the BACK page (sheet y 189..297 mm on the full A4, leaf y 82..148 mm on a
card leaf), so the image is drawn there and turned 180 degrees: folding a flap over
a horizontal crease, on paper printed mirrored for long-edge duplex, reverses both
axes, and the logo then reads upright on the closed, sealed packet. It is kept
clear of the seal tab, of its Bitcoin mark, and of both fold creases. The public
companion leaf carries the same logo on every card, between the serial and the two
QR codes; that leaf is printed simplex, so the image is not turned there.

Print a preview and fold it: placement is verified against the fold geometry, but
only a physical fold proves your printer's registration and orientation.

Folding reference: Method 3 in
https://noteandwish.com/blogs/journal-lab/regency-era-letter-folding-tutorial-jane-austen-style

Automated tests extract PDF text, rasterize and decode the private/address/lookup
QRs using public test vectors, and check page pairing and absence of recovery
words on backs and companion pages. Physical print/fold acceptance remains an
operator step before using any real wallet.

## Card-sized envelopes (`--regency-card`)

The sealed packet is exactly credit-card size, 85.6 x 54 mm, so it drops into a
gift box. Select with `--regency-card` (or `layout = "regency_card"`); the private
`config.toml` is untouched.

```sh
.venv/bin/python btc_envelope_maker/btc_envelope_maker.py --regency-card --preview --config btc_envelope_maker/config.example.toml --out out
```

Each leaf is 171.2 x 148 mm and two leaves stack on one A4 (2 x 148 = 296 mm).
Leaves are centred horizontally (19.4 mm margins) so long-edge duplex mirrors the
back onto the same leaf. One group is still four wallets, so `sheets.pdf` has six
A4 pages:

- 1: inside of envelopes 1 and 2 (top leaf, bottom leaf)
- 2: backs of envelopes 1 and 2
- 3: inside of envelopes 3 and 4
- 4: backs of envelopes 3 and 4
- 5: four public companion cards
- 6: the reverse of the companion leaf - the three-step BlueWallet guide

For N groups, pages 1 through 2N are duplex envelope pairs, and pages 2N+1 through
3N are companion leaves each followed by its own guide back. The pairing holds at
2N+1/2N+2, 2N+3/2N+4 and so on, so a long-edge duplex run stays aligned.

Leaf geometry, measured from the bottom edge of the leaf:

- panel: x 42.8 to 128.4 mm, y 28 to 82 mm (85.6 x 54 mm)
- bottom flap: y 0 to 28 mm, folds up
- top flap: y 82 to 148 mm, folds down; its outer 12 mm (y 136 to 148) is the
  wax-seal tab and lands at y 16 to 28 mm, i.e. 12 mm past the bottom fold
- side flaps: x 0 to 42.8 and x 128.4 to 171.2, fold to the centre line

Fold with the secret face toward you: sides to the centre, bottom up, top down.
The seal tab then overhangs the back by 12 mm; put the wax seal there, never on
the address QR. Cut the two leaves apart on the horizontal cut marks before
folding; nothing is printed on the long edges, so the paper's own edge is the cut.

Print at ACTUAL SIZE / 100%, A4 portrait, duplex, FLIP ON LONG EDGE, then the
companion page simplex.

The inside face carries the recovery words twice: printed as a numbered list and
encoded as a 20 mm QR beside it, so the holder can restore by scanning instead of
retyping. Both are the same secret and both stay inside the sealed panel. The back
carries only the public address QR.

The top flap carries cold-storage guidance and the link
`https://bitposta.com/security` instead of fold instructions — the crease marks are
self-explanatory once the cut marks exist and the folds are hatched.

Line convention on the leaf, after three rounds of the owner asking for a cleaner
sheet:

- CUT: four short SOLID horizontal marks, 25 mm each, one pair at the top edge and
  one at the bottom edge, starting at the leaf's left and right end. There is no
  box around the leaf and no vertical line across it: a printed vertical line that
  runs through the packet either gets folded (the ink cracks) or gets followed
  (the packet is cut in half).
- FOLD: a fine hatched/dashed grey tick at both ends of each of the two horizontal
  creases (14 mm), and the same 14 mm tick at the top and bottom edges of each
  vertical side crease. The side folds are marked only by these four short ticks;
  nothing vertical runs across the packet face.
- SEAL: the red dashed line at the seal-tab boundary is the only red line.
- OUTSIDE FACE: no guide line of any kind. The operator cuts and folds with the
  secret face up.

Never cut a hatched line.

The reverse of the companion leaf carries the buyer-facing BlueWallet guide: three
numbered steps matching the app screens (add now, import wallet, scan) with a small
line-art phone per step, the QR-on-the-envelope / QR-inside-the-envelope
distinction, a red warning, and `bitposta.ir` plus the support mailbox. It holds no
secret and no QR. Two bidi rules apply to every Persian string here: the base
direction is forced RTL (otherwise a line starting with a digit or a Latin word is
ordered left-to-right and the step number and "QR" jump to the opposite edge), and
guillemets are avoided because they are mirrored in an RTL paragraph and print as
`»…«`.

## Big-photo experiment (`btc_envelope_maker_bigphoto.py`)

A standalone copy of the generator for gift orders that carry a custom photo
(`--customer-logo`): same CLI and layouts, the original `btc_envelope_maker.py` is
untouched, and the copy only enlarges the two places the buyer logo is printed.
Without a photo configured the output is identical to the main generator.

- Card-envelope outside face (back of the top flap): frame 56 x 14 mm -> 78.2 x 44 mm
  (`CARD_BUYER_LOGO_CY = 109`, `MAX_W = 78.2`, `MAX_H = 44`). A 16:9 image fills it
  and keeps 3.7 mm clear of the side creases and 5 mm clear of the bottom crease and
  the seal tab; the Bitcoin mark stays on the tab. Still turned 180 degrees so it
  reads upright on the sealed packet.
- Public accounts card (the leaf with two QRs): logo 60 x 9 mm -> 74.7 x 42 mm,
  centred at (48, 108) mm. To make the room the serial moved to 131, the QR row
  (32 mm, unchanged) to 53.5, the labels to 49.5, the address to 42 and the lookup
  link to 37.5; the description block now starts at 33 with height 29 mm, the same
  8.5 pt font, and ends 4 mm above the bottom edge.
