# Design of Macaw

What is decided first, because everything stands on it: the point, the layer, the store, undo, and the one way in.

## Layers of the program

| | Language | Knows about |
|---|---|---|
| `kernels/` | Canary, checked | rows of points. Nothing else |
| `core/` | Humboldt | pictures, layers, selections, undo, commands, files. No windows, no system |
| `app/` | Humboldt | windows, mouse and keys, in [Tailorbird OS](https://github.com/KirtusJ/Tailorbird-OS). It changes a picture only through commands |
| `command/` | Humboldt | the same core as a command on Linux: a text of commands in, pictures out |
| Emperor | | under all of it: Canary and Humboldt become its machine code |
| `tests/` | Python | judges. They share nothing with the rest |

## The point

Four bytes, `0xAARRGGBB` in one number: blue, green, red, opacity. **Colours are not multiplied with the opacity.** Where the mathematics wants them multiplied, it is done on the way, with more bits. Values are those of sRGB as they are stored. Blending happens on them, as browsers and Photoshop do it.

## The layer

A box with points, which has its own place and size and can be larger than the picture. **It grows when somebody paints beyond it**, so nobody ever meets its edge. What is moved out of the picture is still there. Kinds: points, text (its points are made from the text again whenever it changes), adjustment (no points, a rule for everything below). Each has opacity, a way of blending, a mask if wanted, and can be held to the shape of the one below.

## The document and undo

Everything about a picture except its points stands in one block of bytes of fixed size: size, order, names, places, texts, numbers of the stores. So **a step of undo is a copy of that block and the old points of the tiles that changed**, 64 by 64 points each. Going back swaps both, and going forward swaps them again. One mechanism for everything: a stroke, a new layer, a crop, a changed word. There is no action that needs an undo of its own, and so none whose undo can be forgotten.

The store of old tiles is a ring with a fixed size. The oldest steps fall out when it is full. A store of points is free when neither the picture nor any step still names it.

## One way in

Each thing that can be done is a line of text: `ellipse 100 100 80 80`, `opacity 60`, `blur 4`. The windows make such lines, a file can hold them, and a person or a model can type them. What the windows can do a script can do, and the other way round. It also makes the thing testable: judges speak the same language.

## Speed

Points of the finished picture are kept. A change says which box it touched, and only that is put together again. Drawing to the window is separate, and only for what is seen.

## Colour

Rodrick is a scarlet macaw, and he wears what macaws wear: scarlet, yellow, blue, a pale face, and a beak of ivory above and black below. The interface is dark and quiet where the picture is, and colourful where the hand goes: each group of tools has a feather. Colour is never the only sign for something.
