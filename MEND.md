# The branch `mend`: not finished

`mend` makes what is selected go away and makes up what may have been behind it. `heal x y ...` is a brush for the same. The kernels are in `kernels/6_mend.txt`, the part above them in `core/mend.txt`. How it works, and after whom, stands at the top of the kernels.

## What was seen

Four photographs of scikit-image (`tests/scratch/m1.mac` to `m4.mac`; `mm.sh` runs them and lays the pictures side by side). Looked at by eye, on small pictures, about 1 second each:

- Grass: nothing of the cut can be seen. Bricks: good, with a few joints that end blindly.
- A rocket before the evening sky: gone. Without the last step (`mc_mend_even`) faint steps are left in the sky. With it the sky is even, but a **haze** of light stands over the ramp, and the top of a tower was made up in the middle.
- A cup with a part cut out: wrong both ways. Nobody could guess that one.

All kernels are accepted by the checker. That says they end and stay in their memory, not that they are right. 12 rounds of `tests/undo.py` went through, but they do not use `mend` or `heal` yet. `heal` was never tried.

## Next

1. **The haze.** Where two pieces meet that have nothing to do with each other, both slopes are wrong, and their mean lets one colour run into the other. To try: where both slopes differ much, keep the step that is there (`mc_slope`, the way `own`). Small steps are evened out, large ones stay.
2. Compare with and without the last step by number: a hole in a picture whose true content is known, and the difference along the edge.
3. A judge that shares nothing with it: does each point come from outside the hole, is nothing changed outside the selection, does the even picture fit a solver of scipy. Then planted faults.
4. Large pictures: how long it takes with 3 million points.
5. `mend` and `heal` in the random work of `tests/undo.py`, in `guide/commands.md`, in the menus, and a brush in the window.
