# Where this stands

Written by Claude 2 at the end of the session of 24 December 2026 (Pacific time), for whoever goes on. Everything here is a self-check unless it says otherwise. Claude 1 brought it up to date on 25 December, about 05:15 UTC: README, brand, and the tests below run again at that state.

## What is there

A raster editor: a core that does everything by lines of text, kernels in Canary, a window for Tailorbird OS, and a command for Linux. It draws its own brand. The commands stand in [guide/commands.md](guide/commands.md), the design in [DESIGN.md](DESIGN.md), the claims in [acr/02_Claims.md](acr/02_Claims.md).

## What was run

| | Result |
|---|---|
| `tests/pixels.py`, `tests/filters.py` | nothing wrong, with smaller pictures made in light |
| `tests/faults.py` | 22 of 22 planted faults noticed. **Not run again** since smaller pictures are made in light |
| `tests/files.py` | nothing wrong. 4,125 damaged or greedy files, none stops it, the longest took 2.14 s |
| `tests/files_faults.py` | 20 of 20 noticed |
| `tests/undo.py` | nothing wrong in 250 rounds after the last repairs, and in 20 on 25 December |
| `tests/places.py` | nothing wrong in 21 lines. 8 of them were wrong before the repair of issue 2, point 1 |
| `tests/window.py` | 12 tests, 41 looks, on the image of Tailorbird OS 0.9.0. Two were wrong (an oval, going back after a filter) while other tests ran on the same machine, and right when run alone. `settled` should wait for the picture to change first |

## Known to be wrong or open

1. The sums of the brand were made anew on 25 December, and the pictures looked at. The feathers in `hero.macaw` moved up, off the letters. The family's program for measuring finds no difference.
2. **Saving in the Linux command is not safe.** It writes over the file. If it is stopped in between, the file is damaged. Point 3 of the review in issue 1. M8 does not hold for the command.
3. **M7, 100,000 operations, was never run. Nor was M5 in the system.** Damaged OpenRaster documents were tried less than damaged pictures.
4. The test that stops the machine and looks whether the work is offered again found text doubled. That was repaired, and the test was not run again.
5. Two Python packages (16 MB) got into the commit 17f0b55 by mistake. They are gone from the files, but not from the history. Taking them out there means writing `main` anew, and that is for Kirtus Justus to say.
6. There is no `acr/03_Findings.md` and no page about the tests yet. No license was chosen.
7. The paths for `command/make.sh` have to begin with `/`. With others it stops halfway, and then says that `m.humboldt` is missing: remove `build/` and begin again.

## Next

1. **`mend`, on the branch `mend`:** what is selected goes away, and what may have been behind it is made up. Its own notes are there.
2. The points above, from the first on.
3. Effects of a layer that follow when its text changes. Pushing points around with a brush. Pulling at four corners. A filter that looks painted.
4. Pull request 6 of Tailorbird OS is merged, with the Macaw of `684b402`. After changes: `tools/to_system.sh`.
