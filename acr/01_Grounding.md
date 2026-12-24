# 1 Grounding

Read on 24 December 2026 by two helpers with about 50 pages and searches between them, and by me. **Seen** means a page was opened. **Snippet** means only what a search showed of it: such a line is a hint and carries nothing alone. Voices in forums are from people who chose to complain. Nobody here found a survey.

## What people say

| What | Source | What follows here |
|---|---|---|
| Pasting in GIMP made a "floating selection" until 3.0. Its own team says that many were confused by it | [release notes 3.0](https://gimp.org/release-notes/gimp-3.0.html), seen | A paste is a layer. There is no state in between |
| Basic shapes came to GIMP in 3.2, as layers with fill and line. "Can you draw circles yet?" is a standing joke | [release notes 3.2](https://www.gimp.org/release-notes/gimp-3.2.html), seen; [a list of complaints](https://www.gamingonlinux.com/2025/03/gnu-image-manipulation-program-gimp-version-3-0-is-finally-out-now/comment_id=277280), snippet | One drag makes a circle. It is a tool of its own and stands in the first row |
| People painted over text and could not edit it any more | release notes 3.2, seen | Text stays text. Who wants to paint on it is asked first |
| Photopea is praised because it is there at once, and for adjustment layers and layer styles | [a thread](https://hn.nuxtjs.org/item/26768550), seen | It starts to a picture and not to a question. Adjustments are layers |
| Save against export (GIMP 2.8): some hate it, some defend it. The real pain is the round trip: open a JPEG, change it, save the JPEG | [against](https://mail.gnome.org/archives/gimp-user-list/2012-May/msg00009.html), [for](https://mail.gnome.org/archives/gimp-user-list/2012-August/msg00102.html), snippets | One key writes back to the file that was opened, and says what the file cannot hold |
| Krita keeps a copy every 7 minutes, but deletes it when recovery is declined once | [handbook](https://docs.krita.org/sl/user_manual/autosave.html), snippet | A copy is not deleted by one "no" |
| PixiEditor's own review of its first year: trouble with graphics cards, heavy brushes, and wishes from everybody at once | [one year](https://pixieditor.net/blog/2026/07/30/one-year-v2/), seen | No graphics card needed. A list of what it is *not* |

## What failed

[Glimpse](https://www.omgubuntu.co.uk/2021/05/glimpse-gimp-fork-project-on-pause) had users and money, and not enough people for everything that is not code (seen). GIMP's change of engine ran for many years beside its releases ([LWN](https://lwn.net/Articles/497132/), snippet). Pinta stood still for five years after one person stopped ([milestones](https://launchpad.net/pinta/+milestones), snippet). What I take from it, and that is my reading and not a finding of theirs: **decide layers, storage and undo first, and never replace them while people wait.** That is what [the design](../DESIGN.md) begins with.

## How fast it has to be

This is the only part with measurements. People who drag something with a pen on glass notice 2 to 6 ms, and while scribbling about 40 ms ([CHI 2014](https://sites.ualberta.ca/~wfb/publications/C-2014-SIGCHI-Latency.pdf), seen); while writing and sketching about 50 to 60 ms, and nearly 100 when the hand is hidden ([GI 2014](https://sites.ualberta.ca/~wfb/publications/C-2014-GI-Latency.pdf), seen). There were 12 people in each experiment, it is about noticing and not about working worse, and a mouse is not a pen. So: **50 ms from the hand to the picture is the aim, and more than 100 is a fault.**

## The mathematics

| What | Source | What follows |
|---|---|---|
| How layers are put together, and 16 ways of blending | [W3C Compositing and Blending 1](https://www.w3.org/TR/compositing-1/), sections 5 to 10, seen | These formulas, on values as they are stored in sRGB. Others differ, above all in soft light and in linear light: [Krita has two](https://docs.krita.org/reference_manual/blending_modes/lighten.html). The names here say which one is meant |
| Colours that were multiplied with their opacity cannot be brought back in 8 bits: about half of all pairs change, some by 127 | calculated by a helper and once more by me | Layers keep their colours unmultiplied |
| A stroke that adds up in 8 bits stops at half of its strength if each touch is weak | calculated | A stroke is kept in 16 bits |
| Three box blurs for a Gauss are said to be 3 % off. That is so only from a width of about 10. At 2 it is 12 % | calculated | Small widths are calculated directly |
| OpenRaster 0.0.6 | [files](https://www.openraster.org/baseline/file-layout-spec.html), [layers](https://www.openraster.org/baseline/layer-stack-spec.html), seen | The own format is OpenRaster, with what it does not know in one more file inside. Others can open the pictures |
| PNG, third edition | [W3C](https://www.w3.org/TR/png-3/), seen | reads all kinds of depth and interlace, writes RGB and RGBA |

## The family

A third helper studied the languages by running them. What decides most: a call from Humboldt into Canary takes about 30 ns, so rows are handed over and never points; memory that a running program made is not given back, so Macaw brings its own store; 255 texts for each program; there are no sliders, menus or dialogs in the system, so Macaw brings those too.
