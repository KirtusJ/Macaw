# The commands of Macaw

Everything that Macaw does is a line of text. The window writes these lines when you paint, a script has them in a file (`.macaw`), and Taylor answers with them. A line that does not work says why, and changes nothing.

Places are `x y` in points from the upper left corner; x grows to the right, y grows down. Numbers can have parts: `12.5`. Colours are `#rgb`, `#rrggbb`, `#rrggbbaa` or a name: black white red scarlet green blue sky navy teal yellow gold orange brown pink purple grey ivory none. Words with spaces stand between `"`; `\n` in them is a new line. A line that begins with `#` and a space is a remark.

## Pictures and files
| | |
|---|---|
| `new W H [COLOUR]` | a new picture, white if no colour is given |
| `open FILE` `place FILE` `save FILE` | `place` makes a layer of it. `.ora` keeps layers, `.png` `.jpg` `.bmp` do not |
| `size W H` `size 50%` | all of it becomes larger or smaller. With one number the other follows |
| `frame W H [left right top bottom]` | another frame, and nothing is cut off the layers |
| `crop [X Y W H]` | without numbers: to the selection, or to what is there |
| `trim` | cuts away what lies outside of the frame |
| `turn 90 all` `mirror across all` `mirror down all` | the whole picture |
| `info` | what it is made of, in words |

## Layers
| | |
|---|---|
| `layer new [NAME]` | an empty one above the one that is worked on |
| `layer pick NAME` | or its number; the lowest is 1 |
| `layer copy` `cut` `delete` `up` `down` `top` `bottom` `name NAME` `show` `hide` | `cut`: a new layer from what is selected |
| `layer merge` `layer flatten` | with the one below, or all of them |
| `layer hold` `layer free` | seen only where the layer below is |
| `layer mask` `layer unmask` | the selection becomes its mask |
| `layer lock` `unlock` `firm` `loose` `points` | `firm`: painting changes no opacity. `points`: text becomes points |
| `opacity 0..100` | |
| `way WAY` | normal multiply screen overlay darken lighten dodge burn hard soft difference exclusion hue saturation color luminosity plus |

## Selections
`select box X Y W H`, `oval X Y W H`, `path "..."`, `like X Y [TOLERANCE]`, `layer`, each with `alone`, `add`, `less` or `both` behind it. `select all` `none` `invert` `grow N` `shrink N` `soft N`.

## What the hand holds
| | |
|---|---|
| `colour C` `ground C` | the two colours |
| `brush SIZE [HARD [OPACITY [FLOW]]]` | |
| `pen WIDTH [COLOUR]` `draw fill` `draw edge` `draw both` | for shapes |
| `set NAME VALUE ...` | hard opacity flow space round angle square smooth near soft all select font ends build way |

## Painting
| | |
|---|---|
| `stroke [COLOUR] X Y X Y ...` `erase X Y ...` | |
| `clone FROMX FROMY X Y ...` | points from another place |
| `fill [COLOUR]` `clear` `bucket X Y [COLOUR]` | |
| `ramp X Y X Y [straight round mirrored] [stay again back] [inside] COLOUR ...` | a gradient. `inside`: only where the layer has something |

## Shapes
`box X Y W H [ROUND]`, `oval X Y W H`, `circle X Y R`, `shape X Y R CORNERS [INNER% [TURN]]`, `path "SVG PATH"`, `line X Y X Y ...`, `smooth X Y X Y ...`. Behind them can stand a colour, `edge COLOUR WIDTH`, `only` (just the edge), and `wide W` for lines.

## Words
`text X Y "WORDS" [SIZE] [COLOUR] [sans bold mono serif] [left middle right] [turn DEGREES] [apart N] [lines N%]` is a layer of its own. `words "..."` with the same behind it changes it; `words ""` keeps the words.

## Moving
`move X Y`, `turn DEGREES`, `stretch X% [Y%]`, `mirror across`, `mirror down`: the layer, or what is selected of it.

## Filters
`blur N` `sharpen [N [STRENGTH%]]` `grain N% [grey]` `squares N` `edges` `raised` `drawn` `soften`, `enamel [N [STRENGTH%]]` (round edges, light from above on the left), `shadow X Y SOFT COLOUR` and `outline WIDTH COLOUR` (both are layers of their own, below).

## Colours
`invert` `grey` `light LIGHT CONTRAST` `hue DEGREES COLOUR LIGHT` `levels BLACK WHITE [MIDDLE [OUTBLACK OUTWHITE [red green blue]]]` `curve X Y X Y ...` `steps N` `border N` `tone DARK LIGHT` `warm WARM GREEN`. With `adjust` in front it is a layer that changes what is below it, and can be changed again.

## Back
`undo [N]` `redo [N]`
