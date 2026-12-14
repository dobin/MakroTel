# Minitel 1B: display modes, switching and keyboard codes

English implementation reference for a host such as MakroTel connected to the Minitel's peripheral socket (*prise péri-informatique*). The examples assume a local terminal, not a live telephone connection. French key legends are retained so you can find them on the keyboard.

**For a 40/80-column application that keeps the same menu keys, switch between Vidéotex and Mixed.** Use Téléinformatique when you specifically want an ASCII terminal with application-keypad codes. Selecting 40 columns inside Téléinformatique does **not** bring back Vidéotex graphics.

## 1. Which mode am I in?

The 1B has two communications **standards**. Télétel has two display **modes**; Téléinformatique has two screen **widths**. Width alone does not tell you how to render a page or decode a key.

| Standard / mode | MakroTel name | Application area | Display language | Function keys | Default on entry |
|---|---|---|---|---|---|
| Télétel / Vidéotex | `VIDEOTEX` | 40 × 24 | CEPT profile 2, text and mosaics | `13 xx` | Page, uppercase, restricted keyboard, cursor off |
| Télétel / Mixte (Mixed) | `MIXED` | 80 × 24 | ISO 6429 subset, US/French | `13 xx` | Scroll, lowercase, extended keyboard, cursor on |
| Téléinformatique (ASCII data) | `TELEMATIC` | 80 × 24 | Same text display as Mixed | `1B 4F xx` | Scroll, lowercase, extended keyboard, cursor on |
| Téléinformatique, narrow | Same standard, separate width | 40 × 24 | ISO text, **no rendition attributes** | `1B 4F xx` | Local width toggle, not a new protocol |

There are **25 physical rows**: service row **00** plus application rows **01–24**. Columns start at **1**. Power-on selects Vidéotex, row 1 column 1, at 1200 baud. A process attaching to an already powered terminal cannot assume those defaults.

**Wire notation:** groups like `1B 3A 32 7D` are hexadecimal bytes, not printable hex or a line of text. Do not append CR/LF. In symbolic examples `ESC` = `1B`, `CSI` = `1B 5B` (ESC followed by `[`) and `SEP` = `13`. Letters and digits after `CSI` are literal ASCII, case sensitive. The manuals' `7/D` means `0x7D`, not two bytes. `TX` is host → terminal; `RX` is terminal → host.

## 2. Switching from software

| Current state | Destination | TX, complete request | RX, expected acknowledgement |
|---|---|---|---|
| Vidéotex | Mixed, US | `1B 3A 32 7D` (`PRO2 MIXTE1`) | `13 70` |
| Mixed | Vidéotex | `1B 3A 32 7E` (`PRO2 MIXTE2`) | `13 71` |
| Vidéotex or Mixed | Téléinformatique, US, 80 | `1B 3A 31 7D` (`PRO2 TELINFO`) | `1B 5B 3F 7A` (`CSI ?z`) |
| Téléinformatique, either width | Vidéotex | `1B 5B 3F 7B` (`CSI ?{`) | `13 5E` |
| Either Télétel mode | Reset to Vidéotex | `1B 39 7F` (`PRO1 RESET`) | `13 5E` |

**Téléinformatique → Mixed takes two transactions.** Send `CSI ?{`, wait for `13 5E`, record Vidéotex, then send `MIXTE1` and wait for `13 70`. If the second request fails, do not revert the software state to Téléinformatique. For an already confirmed destination, send nothing.

### What changes besides width?

- **Entering Mixed** clears the page, homes the cursor, selects US text, normal white on black, scrolling and lowercase. It enables editing, CSI arrows, Ctrl, Esc and auto-repeat. Télétel protocol commands, routing and function keys still work.
- **Leaving Mixed via `MIXTE2`** restores the 40-column Vidéotex display, page mode, uppercase and standard keyboard. Rebuild the page; do not expect the old 40-column image to reappear.
- **Entering Téléinformatique** initializes an 80-column screen, home position, normal attributes, scrolling, lowercase and an unlocked keyboard. Routing is fixed. Local echo defaults to on locally and off when connected. The Télétel protocol interpreter is inactive: do not send `PRO1/2/3` expecting configuration or replies.
- **Returning via `CSI ?{`** has reset semantics. Reset restores standard routing, keyboard, Vidéotex attributes and cursor-off state. It does **not** change socket speed or guarantee a blank screen: reset clears when the format changes, not when already at the same width. Send `0C` for a known blank Vidéotex page.

Mixed switch replies and `13 5E` go to both socket and modem. `CSI ?z` goes to the initiator, except when the socket initiates while the terminal is connected by modem. Local keyboard entry into Téléinformatique can also produce `CSI ?z` at the socket. A reply can therefore be an unsolicited state change.

### Detection and recovery

In Télétel send `1B 39 72` (operating status). Require **`1B 3A 73 s`**, not just four bytes. Test `s` with masks; the flags are not the whole byte.

| Mask | Set | Clear |
|---|---|---|
| `01` | Mixed, 80 columns | Vidéotex, 40 columns |
| `02` | Scroll (*rouleau*) | Page |
| `04` | Network error correction active | Inactive |
| `08` | Lowercase keyboard | Uppercase keyboard |

On entry to Mixed, `s & 0x0B == 0x0B`; after `MIXTE2`, `s & 0x0B == 0`. This status **cannot detect Téléinformatique's width**. There is no corresponding status service there.

**No reply means unknown**, not necessarily Téléinformatique. Check speed, parity, socket inhibition and pending input. If a reset is acceptable, use **Fnct+T, V** locally, then query again at the existing speed. For host recovery from suspected Téléinformatique, try `CSI ?{` and require `13 5E` or confirm with a fresh Télétel status query. Mixed filters `CSI ?{`; use `MIXTE2` there. Avoid blind probes during a live page: a command for the wrong decoder can become visible text.

### Example: one round trip with the same physical key

```text
TX  1B 39 72                    ask for operating status
RX  1B 3A 73 s                  proceed if (s & 01) == 0
TX  1B 3A 32 7D                 enter Mixed
RX  13 70
TX  1B 3A 6A 43                 choose page mode for a fixed layout
RX  1B 3A 73 s                  verify bit 0 set, bit 1 clear
TX  1B 5B 35 3B 32 35 48 41     write A at row 5, column 25
RX  13 48                       user presses Suite
TX  1B 3A 32 7E                 return to Vidéotex
RX  13 71
TX  0C 1F 45 59 41              clear, then write A at the same position
RX  13 48                       Suite again
```

## 3. Operating the terminal by hand

Hold **Fnct** while pressing the first letter, release, then press the final letter or digit. For example, **Fnct+T, A** means two actions, not three keys at once. An invalid command beeps. **Annulation** cancels a pending command. The yellow special key (*touche spéciale*, **TS**) is a Shift-like modifier, **not** Fnct.

| Keys | Effect |
|---|---|
| **Fnct+T, V** | Reset to Télétel Vidéotex, 40 columns. Works from either standard. |
| **Fnct+T, A** / **Fnct+T, F** | Enter or reinitialize Téléinformatique, 80 columns, US / French. **Neither selects Mixed.** |
| **Fnct+E, F** | Téléinformatique only: toggle 80 ↔ 40, clear and home, retaining the chosen alphabet. The host has no equivalent width toggle. |
| **Fnct+E, P** / **Fnct+E, R** | Page / scroll. In Téléinformatique this choice is local only. |
| **Fnct+C, E** / **Fnct+C, V** | Télétel: extended / standard Vidéotex **keyboard**. `C,V` does not switch the screen to 40 columns. |
| **Fnct+C, C** | Extended Vidéotex: toggle CSI / single-byte C0 arrows. Not a Mixed width or cursor-visibility command. |
| **Fnct+C, M** | Toggle default letter case. |
| **Fnct+T, E** | Toggle echo. Locally, use this if typed text appears twice because the host also echoes it. |
| **Fnct+P, 3** / **1** / **4** | Socket speed 300 / 1200 / 4800 baud respectively. No speed acknowledgement for a keyboard change. |
| **Fnct+P, I** | Toggle socket inhibition (letter **I**, not digit **1**). Check the service-row indicator if communications stop. |

Only the host, network or attached peripheral can request **Mixed**. The front-panel route to 80 columns changes the **standard** and therefore the function-key encoding.

## 4. Keyboard → host

### Function keys

The first two display modes share the middle column. Téléinformatique uses `ESC O` (uppercase letter O, `4F`, not zero) followed by a final byte. The lowercase finals `l`, `m`, `n` matter.

| Key legend | Vidéotex / Mixed | Téléinformatique, 40 or 80 | Suggested event |
|---|---|---|---|
| Envoi | `13 41` | `1B 4F 4D` (`M`) | Submit |
| Retour | `13 42` | `1B 4F 52` (`R`, PF3) | Back |
| Répétition | `13 43` | `1B 4F 53` (`S`, PF4) | Repeat / refresh |
| Guide | `13 44` | `1B 4F 6D` (`m`) | Help |
| Annulation | `13 45` | `1B 4F 51` (`Q`, PF2) | Cancel |
| Sommaire | `13 46` | `1B 4F 50` (`P`, PF1) | Contents / menu |
| Correction | `13 47` | `1B 4F 6C` (`l`) | Correct |
| Suite | `13 48` | `1B 4F 6E` (`n`) | Next |

**Connexion/Fin** is a connection control, not an ordinary ninth menu key. For the local socket, **TS+Connexion/Fin** sends `13 49` in normal Télétel or `1B 29 34 0D` in Téléinformatique. The unmodified key acts on the modem; do not rely on receiving it locally. **Ctrl+Connexion/Fin** generates a break, not a printable sequence.

In Téléinformatique **Fnct+0** through **Fnct+9** send `1B 4F 70` through `1B 4F 79` (`ESC O p` through `ESC O y`). Plain digits are still `30`–`39`.

**Optional PAD-X3 exception:** if enabled locally with **Fnct+T, /**, Télétel function keys use four bytes instead of `SEP`. For `13 4n`, send/expect `1B (20+n) 34 0D`, except `n=5` uses `2F` instead of `25`. Thus Envoi becomes `1B 21 34 0D`. Reset does not cancel this option; normally power-cycle to clear it.

### Editing and control keys

Vidéotex starts restricted. Enable the extended keyboard before depending on arrows, editing, Ctrl, Esc or auto-repeat. Mixed and Téléinformatique start extended. **Retour**, **Envoi** and the bent-arrow **carriage return** key are three different inputs.

| Key | Normal CSI keyboard | Extended Vidéotex with C0 arrows | TS + key on CSI keyboard |
|---|---|---|---|
| Up | `1B 5B 41` | `0B` VT | `CSI M` delete line |
| Down | `1B 5B 42` | `0A` LF | `CSI L` insert line |
| Right | `1B 5B 43` | `09` HT | Insert character / insertion mode (see note) |
| Left | `1B 5B 44` | `08` BS | `CSI P` delete character |
| Carriage return | `0D` CR | `0D` CR | `CSI H` home |

`Ctrl+Left` gives `7F` DEL; `Ctrl+carriage return` requests clear page (`CSI 2J`). `Ctrl+A`…`Ctrl+Z` give `01`…`1A`, including `Ctrl+H/I/J/K` = `08/09/0A/0B` and `Ctrl+X` = `18`. Esc alone is `1B`. C0 arrow mode removes keyboard line/character insertion and deletion.

**Evidence limit:** the scanned guide identifies the modified editing actions, but the detailed STUM emitted-byte table is missing from the OCR. The modified CSI spellings above follow MakroTel's `minitel_constants.py`. It expects `CSI 4h` for TS+Right. Capture that key on the target unit before assuming it always toggles insertion or emits `CSI @`; these are distinct display commands.

### Receiving a byte stream

- Keep a buffer across reads. `13` needs a second byte; `13 41` is Envoi, `13 70` a mode reply, `13 5E` a reset. Never treat all `13` bytes as XOFF.
- Distinguish `ESC O …`, `ESC [ …`, protocol replies and a lone Esc. Give an isolated Esc a short inter-byte timeout. Match the **entire** expected reply, preserving unrelated keys. For example `CSI ?z` is four bytes, not a three-byte arrow.
- Decode a Vidéotex `19` accent sequence as one character, not three keystrokes. Normalize both function-key tables to the same application events before dispatch.

## 5. Host → display

### Position, erase and edit

Both display languages accept the following **on rows 1–24**. For `CSI`, write parameters as ASCII decimal digits, **row first**. Omitted movement counts default to one. Spaces in symbolic notation are only separators.

| Operation | Sequence | Notes |
|---|---|---|
| Home / position | `CSI H` / `CSI r;cH` | `(5,25)` → `1B 5B 35 3B 32 35 48`. Not row 00. |
| Up / down / right / left | `CSI nA` / `nB` / `nC` / `nD` | Stop at the edge; no wrapping or scrolling. |
| Erase display | `CSI J`, `CSI 1J`, `CSI 2J` | Cursor through end, start through cursor, whole page. Home separately. |
| Erase line | `CSI K`, `CSI 1K`, `CSI 2K` | Same choices within the row. |
| Insert / delete characters | `CSI n@` / `CSI nP` | Shift within one row; displaced characters at the right are lost. |
| Insert / delete rows | `CSI nL` / `CSI nM` | Starting at the current row. |
| Start / end insert mode | `CSI 4h` / `CSI 4l` | Lowercase `l` to end; not digit `1`. |

**Page** wraps between application rows 24 and 1; **scroll** shifts the page when output overflows. Row 00 stays fixed. In Vidéotex, BS/HT step left/right by one cell and can cross row boundaries; LF/VT move down/up, CR returns to column 1. `0A` alone is not CR+LF. Prefer absolute positioning for a page renderer. Avoid accidental overflow at the bottom right, especially with scrolling enabled.

### Vidéotex, 40 columns

| Function | Bytes | Important side effect |
|---|---|---|
| Clear and home / home only | `0C` FF / `1E` RS | FF clears rows 1–24. Both reset the drawing context. |
| Direct address | `1F (40+r) (40+c)` | Hex base `40` plus **numeric** row and column. `(5,25)` → `1F 45 59`. Resets character attributes and selects G0. |
| Read position | `1B 61` | Reply `1F (40+r) (40+c)` in Vidéotex. |
| Cursor on / off | `11` / `14` | Different from `13`, the function-key prefix. |
| Erase to end of line | `18` CAN | Fills with current spaces; cursor stays put. |
| Text / mosaics | `0F` SI / `0E` SO | G0 / G1. SO cancels enlarged size and inverse; SI does not restore them. |
| One supplementary character | `19` SS2, then G2 code | Accent codes also require a base letter. |
| Repeat previous glyph | `12 (40+n)` | `n` extra copies, 1–63, with current attributes. `41 12 49` gives ten A's total. |
| Bell | `07` | Short audible tone. |

`US` direct addressing is compact but resets state. `CSI r;cH` moves without the same reset. A renderer that optimizes away “unchanged” attributes must know **which positioning command it sent**.

| Vidéotex appearance | Bytes |
|---|---|
| Foreground / background | `1B 40`…`1B 47` / `1B 50`…`1B 57` |
| Blink / steady | `1B 48` / `1B 49` |
| Normal / double height / double width / both | `1B 4C` / `1B 4D` / `1B 4E` / `1B 4F` |
| Underline off / on in G0; contiguous / separated in G1 | `1B 59` / `1B 5A` |
| Normal / inverse | `1B 5C` / `1B 5D` |
| Conceal / reveal zone | `1B 58` / `1B 5F` |

Color indices 0–7 are black, red, green, yellow, blue, magenta, cyan, white. The monochrome CRT shows brightness levels, not RGB. **Brightness order** from dark to light is 0, 4, 1, 5, 2, 6, 3, 7.

**Zone attributes cost a cell.** In G0, background, underline and concealment are pending until a space (`20`) establishes a delimiter. One space can commit several changes. For example `1B 51 20 41` sets a red-level background, writes a delimiter space, then A. Overwriting the delimiter can change the rest of the row. A G1 mosaic commits the background itself. When diffing, redraw affected zones, not only the cells whose letters changed.

Double-height glyphs are anchored at the **bottom left**, covering the row above. Height doubling is ignored on rows 0 and 1; a double-width glyph starting at column 40 loses its extra width. Avoid character insertion/deletion through enlarged text.

**Accents:** `19`, then grave `41`, acute `42`, circumflex `43`, diaeresis `48` or cedilla `4B`, then the base letter. Examples: `é` = `19 42 65`, `è` = `19 41 65`, `ç` = `19 4B 63`. These are not UTF-8. For a solid mosaic run, `0E 5F 12 49 0F` draws ten blocks and returns to text.

### Mixed and Téléinformatique text

The application rows use a **subset** of ISO 6429, not a general VT100 or modern ANSI console.

- `0F` (SI) selects US G0; `0E` (SO) selects French G1, **not mosaics**. The change does not require re-entering the mode. Examples in French: `40` → à, `5B` → °, `5C` → ç, `5D` → §, `7B` → é, `7C` → ù, `7D` → è. Thus `0E 7B 0F` prints é and resumes US text. Some glyphs differ by character generator. Avoid braces and similar punctuation as essential line art.
- At 80 columns the four combinable attributes are increased intensity, underline, blink and inverse. Foreground and background colors are fixed. There is **no** Vidéotex sizing or mosaic support. In narrow Téléinformatique, rendition sequences are filtered.
- Use `CSI Ps m` for rendition. The standard SGR values to try are `0` normal, `1` bright, `4` underline, `5` blink, `7` inverse. The numeric table is lost in the supplied STUM OCR; check individual resets such as `22/24/25/27` on hardware. Prefer reset then reapply, **one parameter per command**. RTIC accepts up to two parameter substrings; TELIC/MATRA generally accept one except for cursor positioning.
- The cursor is a blinking underline and **cannot be turned off** on the main screen. Do not rely on `CSI ?25l`. Park it deliberately. `CSI 2J` followed by `CSI H` is a useful clear-and-home pair.
- `ESC 7` / `ESC 8` save / restore position, attributes and character set. `ESC c` reinitializes the text screen to 80 columns, clears even row 00, homes, selects US and resets attributes. It is **not** a return to Vidéotex.
- Téléinformatique accepts `CSI 2h` / `CSI 2l` to lock / unlock the keyboard and `CSI ?{` to leave the standard. Mixed filters these commands and `CSI i` (print). Do not send Vidéotex `18` to erase ISO text: CAN is an error/cancel control there.

### Row 00 is not an application row

The service row uses Vidéotex-style addressing even above an ISO screen. Columns 1–36 (40-wide) or 1–72 (80-wide) are for service messages; the terminal uses 37–40 or 73–80 for indicators. Keep ordinary page content out of both regions.

Enter with `1F 40 (40+c)`; for example `1F 40 41` selects column 1. In 80 columns the largest direct column is 63 (`7F`); use HT/BS to move farther. Exit with **LF `0A`** to restore the previous application position and context. In Mixed and Téléinformatique this is the only documented return from row 00. CSI positioning does not address it. Do not expect normal 80-column styling or mosaics there.

## 6. Serial link and Télétel configuration

Use **7E1** (7 data bits, even parity, one stop), full duplex, initially **1200/1200** baud. The telephone modem's 1200/75 is **not** the local port rate. Disable automatic XON/XOFF handling for interactive use: `13` is also SEP. With ten transmitted bits per character, 1200 baud is about 120 bytes/s: 960 plain cells take 8 seconds, 1,920 take 16, before positioning and attributes. Differential updates matter.

`PRO1` = `1B 39`, `PRO2` = `1B 3A`, `PRO3` = `1B 3B`, followed by one, two or three bytes respectively. These commands apply in **Télétel only**. The table assumes normal acknowledgement settings. Replace `op` with `69` for START or `6A` for STOP.

| Operation | TX | RX |
|---|---|---|
| Set scroll / page | `1B 3A op 43` | `1B 3A 73 s` |
| Set lowercase / uppercase | `1B 3A op 45` | `1B 3A 73 s` |
| Query keyboard | `1B 3A 72 59` | `1B 3B 73 59 k` |
| Extended keyboard on / off | `1B 3B op 59 41` | `1B 3B 73 59 k` |
| C0 arrows on / off (extended Vidéotex) | `1B 3B op 59 43` | `1B 3B 73 59 k` |
| Query socket speed | `1B 39 74` | `1B 3A 75 b` |
| Set socket speed | `1B 3A 6B b` | `1B 3A 75 b` at the accepted speed |
| Query routes into screen | `1B 3A 62 58` | `1B 3B 63 58 r` |

Keyboard status `k & 01` means extended; `k & 04` means C0 arrows. To enable CSI arrows in Vidéotex, send `1B 3B 69 59 41` then `1B 3B 6A 59 43`, consuming each reply. Do not confuse the keyboard query with `1B 39 72`, the shorter operating-status query.

Speed byte `b`: `52` = 300, `64` = 1200, `76` = 4800. The base 1B specifies these three rates, **not 9600**. Finish transmitting at the old speed, change the host UART for the reply, and re-query if the reply was lost. An unsupported rate is acknowledged at the old speed. Set speed before entering Téléinformatique.

**Echo and routing:** Télétel commands name the receiver before the sender. `1B 3B 60 58 51` disconnects keyboard → screen; `1B 3B 61 58 51` reconnects it. Screen route status `r & 02` reports this path. Do not confuse sender `51` (keyboard) with `52` (modem). Local routing can involve the modem loop; check actual echo after reset. In Téléinformatique use **Fnct+T, E**, not a Télétel routing command.

## 7. Applying this to MakroTel

These are implementation recommendations, not additional terminal commands. Paths are relative to `C:\Users\dobin\Repos\MakroTel`.

| Area | What to change or check |
|---|---|
| `terminals\terminal_minitel.py` → `set_new_video_mode()` | `_set_mode()` already knows the Mixed transactions, but the outer method handles only Vidéotex and Téléinformatique. Add a Mixed path using ISO rendering **and Télétel input**. Do not return success or swap renderers on a failed switch. |
| `_set_mode()` and `identify_mode()` | Record successful intermediate transitions. Validate reply prefixes and payloads; replace “no four-byte reply = Téléinformatique” with an unknown/recovery state. |
| `call()` and input parsing | Avoid discarding pending keystrokes before a transaction. Separate reply matching from key events; handle partial reads and unsolicited reset notices. |
| `terminals\video_telematic.py` | Share the ISO display subset with Mixed. Suppress unsupported color and cursor-hide requests. Check 40-column limits in helpers such as `repeat()` before using them across an 80-column row. |
| `terminals\video_teletel.py` and `framebuffer.py` | After a confirmed switch, invalidate the old frame, cursor, charset, attribute and echo assumptions. Recompute layout, reapply page/keyboard policy, then repaint. Account for G0 zone delimiters and double-height footprints. |

**Useful hardware checks:** power on and capture status; switch to Mixed and press Suite (`13 48`); switch to Téléinformatique and press Suite again (`1B 4F 6E`); toggle **Fnct+E, F** and verify the key stays the same at 40 columns. Return with `CSI ?{`, confirm `13 5E`, then draw a mosaic. Also test a key arriving just before an acknowledgement and a failed second leg of the two-step switch.

## Source map and confidence

This is a focused synthesis, not a translation of the modem, printer or electronics chapters. Printed page numbers refer to the manuals, not PDF viewer indices.

| Local source | Where to check |
|---|---|
| `specs_full.md` — *Spécifications Techniques d'Utilisation du Minitel 1B* (STUM) | Part 1, screen and peripheral socket; Part 2 ch. 2, Vidéotex and Mixed display (pp. 82–108); ch. 3, keyboard (pp. 109 onward); ch. 6 §§8–13, speed, keyboard, status, transitions and reset (especially pp. 144–146). |
| `specs_full.md`, Part 3 | Ch. 1, local settings and fixed routing (pp. 156–158); ch. 2, ISO screen (pp. 160–169); ch. 3, data keyboard (pp. 174–181). |
| `pdfs\minitel_1b.pdf` — *Notice à usage professionnel* | Printed pp. 3–6 for modes, pp. 9–11 for physical keys and exact `ESC O` finals, pp. 12–13 for Fnct commands. The scans preserve tables missing from `minitel_1b.md`. |
| `Mode d'emploi M1B.md`, `pdfs\Mode d'emploi M1B.pdf`, `STUM M1B.md` | Operator terminology, keypad behavior and architecture. The short English STUM fragment's “40 rows” conflicts with the detailed screen chapter: **40 is a column count**. |
| MakroTel `terminals\minitel_constants.py`, `terminal_minitel.py`, `video_telematic.py` | Implementation cross-check, not proof of hardware support. |

The OCR sometimes confuses `1`/`l`, `O`/`0` and hex digits. In particular the return command is **`1B 5B 3F 7B`**, confirmed by the repeated reset description and Part 3; the isolated `8/F` transcription is not a valid seven-bit code. The numeric SGR and modified editing-key caveats above are intentional.
