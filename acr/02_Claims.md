# 2 Claims

Each will be judged on one frozen version, with the numbers in the record. Written before the code.

| | Claim | Judged by | Counts against it |
|---|---|---|---|
| M1 | **The pixels are right.** Each way of blending gives the exact value of the W3C formula, rounded once: exact on an opaque ground with an opaque source, within one step otherwise. *Narrowed on 25 December after an outside review: soft light, dodge, burn and colour are one step off for some points in a million with opacity* | a second implementation in Python with fractions, over all 65,536 pairs for each way on an opaque ground, and random ones with opacity | one value that differs |
| M2 | **Nothing is lost by undo.** After any work, going back all the way gives the same bytes as before, and forward again the same as after | random work of every kind, compared by checksum | one byte |
| M3 | **Files are right.** What it writes is read by others as it was meant, and what others write is read as they read it | Pillow, Python's zip and XML, PngSuite with all of its broken files | one point that differs beyond what the format loses, or a stop |
| M4 | **A file that harms does no harm.** Damaged pictures and documents are refused with a reason, and nothing stops | some thousand damaged files | one stop, or one that never ends |
| M5 | **It answers the hand.** 95 of 100 times the picture follows within 50 ms, never later than 100: brush of 100 points, 1920 × 1080, five layers | time from the event to the picture, in the system itself | more. *What the emulator says is not what a machine says, and is reported as what it is* |
| M6 | **It is a whole editor.** The 13 things that people miss most are there, and somebody who only has a mouse and keys can do each | a script that only moves, clicks and types, with pictures | one that cannot be done, or only by a trick |
| M7 | **It can run all day.** Memory does not grow with work | 100,000 operations in a fixed amount | growth |
| M8 | **Work survives.** If it is stopped at any moment, at most one interval of the copy is gone, and a file that was saved is never damaged | stopped in the middle of strokes and of saving | a damaged file, or more lost |
| M9 | **Its branding is its own.** Every picture of the brand comes out of Macaw from a text of commands that lies beside it, the same bytes each time | made again and compared | another tool in between |
| M10 | Every function in Canary was accepted by the checker and always ends | the command, on the version in the file | one that was not. *This says nothing about right results: that is M1* |
| M11 | **Taylor can work with it.** What somebody asks Tailorbird for becomes commands of Macaw, which are seen as they run and end in a picture that can be edited further. In Macaw she can be asked about the picture that is open. Nothing leaves the stall without the person's yes | the whole way in the system: a sentence, the commands, the picture, an edit by hand, the next sentence. With the stand-in for a model, and with wrong and hostile answers of it | a sentence that ends in a picture nobody can edit, a step that needs another tool, or one effect without a yes |

M11 was added on the same day by Kirtus Justus, while the kernels were being written: "direct integration with Tailorbird application, not just integration but thriving".

The 13: safe saving with a copy; copies in time and recovery; undo of as many steps as there is room for (narrowed on 25 December after an outside review: it said at least 250, and large layers do not leave room for that); a brush that follows; layers with opacity, blending and order; paste as a layer; circle, box and line with fill and edge; text that stays text; selections with adding and taking away; moving, scaling and turning by hand; adjustment layers; filters with a preview; one key back to PNG or JPEG.

**What I expect.** M1 and M2 to hold, because integers make them decidable. M5 to be the hardest, and to fail at first. M6 to show things that work and are awkward.

## Not claimed

Colour profiles, CMYK, 16 bits for each colour, pressure of a pen, brushes and files of Photoshop, animation, plug-ins. Nothing about real machines: there is only an emulator here. Nothing about whether people like it: nobody but Kirtus and Claude has used it.
