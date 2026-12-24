# How the written chapters are made

One file per chapter: `book/lNN-chNN.md`. It appears under the video as a textbook chapter. Readers are university students meeting the topic for the first time.
Many read English as a second language. The approved style is Lecture 1: read `l01-ch07.md`, `l01-ch05.md` and (for a recap chapter) `l01-ch10.md` before writing.

## Commands (from `website/`, with PYTHONUTF8=1)
- `python sources.py 2 [chapter]`: narration with scene start times, video length, page address and code files of a chapter.
- `python figures.py 2`: draws `drawings/l02.py` into `book/figures/`.
- `python preview.py 2 [chapters] --out <scratch folder>`: checks text, layout and labels, and saves `figures-1366.png`, `figures-390.png` and `page-NN.png`. Look at the pictures.

## What a chapter holds (1,100 to 1,600 words)
1. An opening paragraph with no heading: what question the chapter answers and why it matters.
2. Five to eight `## Title {m:ss}` sections following the video. The time is where that part starts in the video. Leave it out if the video has no such part.
3. A concrete example before the general rule. Derive formulas step by step, then check them against the example.
4. Two to four figures. Explain in the text what to look for in each one.
5. Real code and real output where the video has them, then a plain account of the lines that matter.
6. At least three exercises with worked answers. Test understanding, not only arithmetic. The recap chapter has four or five.
7. `## In short` (3 to 5 bullets), then one sentence that links to the next chapter. The last chapter links to the next lecture, `/lecture-N/`.

It is a textbook, not a transcript. Explain what the video had no time for, add the detail a careful reader wants, and do not refer to what is "on screen".
A recap chapter has: the story in steps with links to each chapter, a table of the formulas or calls, one problem worked from start to finish, the common mistakes, and "Test yourself".

## Truth
- Measured numbers and program output come only from the chapter's own `code/` files (`RESULTS.md`, `numbers.json`, run files). Copy them exactly. Say what machine, how many runs, and median or best.
  Never use anything in a `discarded*` folder or marked as noisy, superseded or contaminated. Never invent output. Never run a benchmark.
- Recompute every derived number with Python, not in your head.
- If you make up a number for an example, say that it is an example. Diagrams that simplify say "schematic" in the caption.
- If the video and the files disagree, the files win: leave out or correct the claim and report it. If the lecturer's slide has an error that the chapter corrects, say so politely ("as printed, the program ...").
- Technical claims must hold for the OpenMP or MPI standard, not only for this laptop. If you are unsure of a claim, leave it out.
- Never include a person's name, email, user name or a folder path from the computer.

## Plain writing
Short sentences and everyday words. Say "you" and "we". Define each term in bold at first use. One idea per paragraph. No filler, no hype, no em dashes, no rhetorical build-up,
no "not X but Y" for effect, no forced groups of three. Use the same word for the same thing every time. British spelling.

## Markup
`book.py` supports only this:
- `## Heading {m:ss}`, paragraphs, `- ` and `1. ` lists (one line per item, no nesting), `| tables |`, `**bold**`, `*italic*`, `` `code` ``, `[text](/lecture-2/3-lmm-mmm/)`.
- `$inline maths$`, and display maths between two lines that hold only `$$`. No dollar signs for money. Keep a formula narrower than about 330 px on a phone: break long ones with `aligned`.
- Code between lines of three backticks, with no language name. At most 72 characters per line. Shorten bookkeeping and say so.
- `:::note Title` ... `:::` for an aside. One or two per chapter.
- `:::exercise`, the question starting `**1.**`, a line `---`, the answer, `:::`.
- `:::figure l02-ch03-name.svg | Caption.` on one line.
- `:::bars` + JSON + `:::`. Keys: `title`, `names` {ink: meaning} (the legend), `endname` (what the end label measures), `rows` [{`label`, `parts` [[value, ink], ...], `end`}], `max`, `caption`.
  Labels have 78 px: at most about 18 characters. Set `max` about 20% above the longest bar, or 45% when the end labels are long. Bars start at zero.
- `:::lines` + JSON + `:::`. Keys: `title`, `x`, `unit`, `xlabel` (short: 35 characters), `ylabel`, `ymax`, `yticks`, `series` [{`name` (10 characters), `ink`, `y`}], `caption`.
  `x` is drawn on a log2 axis, or evenly with `"axis":"linear"`. `"yscale":"log"` with `"ymin"` for a log y axis. Series that end at the same height have overlapping names: use bars instead.
- Inks: `teal`, `copper`, `blue`. At most three. Use copper for measured or serial, teal for predicted or parallel, unless the chapter needs something else. Captions say what the reader should conclude.
- Inside JSON write `\\` for a backslash, and no `$` maths in names or labels.

## Diagrams
`drawings/lNN.py` starts with `from figures import *`. Helpers: `box(x, y, w, h, text, ink, size)`, `say(x, y, text, name, anchor, size)`, `wire(path, colour)`, `arrow(x, y, colour)` (down), `panel(alt, height, title, *parts)`, `save(name, *panels)`.
Look at `drawings/l01.py`. A panel is 340 wide, with content between x = 16 and 324. Two panels sit side by side on a computer and stack on a phone, so captions say "in the first picture" and "in the second", never "on the left". Use an even number of panels where you can.
Text is at least 12 px. Write a useful `alt`. Nothing may overlap or touch. The drawing must agree with the text exactly: check every arrow, index and count.
