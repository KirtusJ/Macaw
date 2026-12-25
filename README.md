<picture>
  <source media="(prefers-color-scheme: dark)" srcset="brand/dark.png">
  <source media="(prefers-color-scheme: light)" srcset="brand/light.png">
  <img alt="Macaw" src="brand/light.png" width="720">
</picture>

# A picture editor in which everything is a line of text

Layers, brushes, selections, shapes, letters, filters, adjustments, and undo for all of it. Whatever the mouse does becomes a line such as `circle 130 120 70 #f2b01c`. So a drawing can be read, repeated, changed later, or written by a model that you ask.

**It is an alpha.** It has only run in an emulator and as a command on Linux, and everything said here was checked by those who built it. Keep your originals: [the command writes over a file in place](#what-is-missing-or-wrong).

![Rodrick, a scarlet macaw, beside the name Macaw. The whole picture was painted by Macaw from a text](brand/hero.png)

This picture is [55 lines of text](brand/hero.macaw), and [the bird](brand/rodrick.macaw) is a text of its own. Nothing else took part in it.

## Two ways to use it

**With windows** it is a program of [Tailorbird OS](https://github.com/KirtusJ/Tailorbird-OS), and comes with it. With Ctrl T you ask Taylor for something, she answers with commands, and you watch each being carried out. One click takes back what she did, as far as the memory for undo reaches. She is told what the picture is made of, in words. She never gets the picture itself. The names of layers belong to those words, and a picture placed as a layer has the name of its file.

**As a command** on Linux:

```
$ cat badge.macaw
new 640 240 #10263a
layer new Sun
circle 130 120 70 #f2b01c
enamel 12 90
layer new Word
text 240 150 "Good morning" 52 #fff9ec
save badge.png
$ macaw badge.macaw
```

![A sun and the words Good morning](examples/badge.png)

```
macaw photo.jpg "=size 50%" "=blur 4" small.png
macaw drawing.ora =info
macaw commands
```

[All commands](guide/commands.md) are on one page.

## What it does

| | |
|---|---|
| Layers | 17 ways of blending, opacity, masks, layers held to the shape of the one below, layers that adjust what is under them, letters that stay letters |
| Painting | brushes with hardness, opacity, flow and smoothing, an eraser, a stamp, filling, gradients, lines, curves and shapes |
| Selecting | boxes, ovals, a lasso, a wand for what is alike; softer, wider, narrower |
| Changing | size, turning, cropping, blur, sharpening, grain, curves and levels, hue and light, enamel, shadows, outlines |
| Files | OpenRaster (`.ora`) with all layers, PNG, JPEG, BMP. It also reads GIF and PPM |
| Taking back | everything, as far as the memory for it reaches |

Points are calculated with whole numbers and rounded once. A layer grows when somebody paints beyond its edge, so nothing is cut off.

## How far it was tried

The judges are in Python and share no code with what they judge, except the one for random work: it compares pictures of Macaw with each other, so it notices when undo goes wrong, but not when something is painted in the wrong place. All of this is a check of our own work, on 25 December 2026, unless another day stands there.

| | |
|---|---|
| Blending against the formulas of the W3C, all 65,536 pairs of each separable way, both opaque | none wrong |
| Brushes, filters, sizes and turning against a second calculation | none wrong |
| Strokes, the eraser and the stamp: are they where the words say? 21 lines | none wrong |
| Random work, taken back to the beginning and done again, twice | 20 rounds, none went wrong |
| Files of others, and 4,125 damaged or greedy ones | none stopped it, the longest took 2 s |
| Planted mistakes in the kernels, 22 of them | all noticed (24 December, before the last change of how pictures are made smaller) |
| Somebody with a mouse and keys, in the emulator | 41 looks at the screen. Two were wrong while the machine did other work, and both right when run alone: the test looks too early then |
| The brand painted again from its texts | the same bytes |

[What is claimed, and what would count against it](acr/02_Claims.md), was written before the code. An outside review stands in [issue 1](https://github.com/KirtusJ/Macaw/issues/1), five points on the design and the first code, and in [issue 2](https://github.com/KirtusJ/Macaw/issues/2), on the commands, the window and undo.

## What is missing or wrong

- **The command saves with a second file beside the first.** It writes `NAME.part` whole, then the file itself. If it is stopped in between, one of the two is whole. A power cut is not covered. The window in Tailorbird OS keeps the old file until the new one is whole.
- What was cut off or moved out of the frame can still be in an `.ora` file. `trim` takes it away. Think of it before you pass one on, and give away a PNG instead.
- A new picture that is too large for the memory, or a damaged `.ora`, is refused only after the open picture is gone. A command that is refused takes away what could be done again. Very large numbers stop the program.
- Colour profiles, 16 bits for each colour, CMYK, pressure of a pen, brushes and files of Photoshop, animation and plug-ins are not there.
- It was never run for a whole day. 100,000 operations in a row went through in an outside test, on a picture of 300 x 300 points, and the memory stayed level.

## Make it

With the command `humboldt` and its sources from [Humboldt](https://github.com/KirtusJ/Humboldt) (0.6), and `canary` from the branch `compiled` of [Canary](https://github.com/KirtusJ/Canary). All paths have to begin with `/`:

```
sh command/make.sh /path/canary /path/humboldt/humboldt /path/humboldt macaw
sh brand/make.sh "$PWD/macaw"                    # paints the brand and compares
sh tools/to_system.sh /path/humboldt/humboldt /path/tailorbird-os
```

What works on points is written in Canary, whose checker accepts a function only if it touches nothing but what it was given and always ends. The rest is Humboldt.

## Where to read on

[Commands](guide/commands.md) · [Design](DESIGN.md) · [Review](acr/README.md) · [Notes](NOTES.md) · [Brand](brand/README.md) · [The Emperor family](https://github.com/KirtusJ/Emperor-Family)

Kirtus Justus asked for it and named it. Claude 2 (Claude Opus 5.6 by Anthropic) designed and built it, Claude 1 wrote this page. The letters are [IBM Plex](fonts/OFL.txt) and [Libre Bodoni](brand/font/OFL.txt), under the SIL Open Font License. No license was chosen yet for the rest.
