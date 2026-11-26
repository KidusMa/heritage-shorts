# Project Report: Heritage Short

**Project:** *Questions Worth Asking: the Ethiopian Student Movement*  
**Report date:** 26 November 2026  
**Project type:** Storyboard-driven AI short-film pipeline

## Executive summary

Heritage Short is a Python and FFmpeg pipeline that produces short narrated
films from a single structured storyboard. The film introduces the Ethiopian
Student Movement through questions of land, poverty, political power, and
equality. It is designed for young Ethiopians and their parents, with Amharic
and Afaan Oromo narration, English subtitles, and both vertical and horizontal
formats.

The repository currently contains four rendered MP4s: one for each combination
of two narration languages and two aspect ratios. Their media metadata was
checked locally: all are approximately 79.8 seconds long, within the project's
60–90 second target. This confirms that the production pipeline has generated
deliverables, but not that the film has passed audience testing or native-speaker
review. Those evaluation records are still incomplete.

## Project goals and creative approach

The intended audience is young Ethiopians (roughly ages 18–30) in Ethiopia and
the diaspora, as well as their parents' generation. The film aims to prompt
respect and curiosity without glorifying the movement or claiming to resolve
its contested legacy.

The storyboard contains ten shots, moving from the university and student
curiosity through the land question, protest, debate, repression, famine, and an
open-ended conclusion. The visual approach uses anonymous figures, backs, and
silhouettes in a painted style rather than depicting identifiable historical
people or presenting generated images as archival footage.

## System and production method

The project is implemented as a local, staged pipeline:

1. Validate the storyboard against its JSON Schema.
2. Generate per-shot narration for each configured language.
3. Generate one image keyframe per shot.
4. Create moving clips using imported Wan clips when available, or FFmpeg Ken
   Burns motion otherwise.
5. Use the configured music file, or generate a temporary synthetic pad if it
   is missing.
6. Assemble the shared picture track with language-specific narration, English
   subtitles, music mixing, and an AI disclosure end card.

[`storyboard.json`](storyboard.json) is the central production contract.
[`run.py`](run.py) coordinates stages and supports running the complete pipeline
or an individual stage. [`ARCHITECTURE.md`](ARCHITECTURE.md) documents the stage
interfaces and external generation boundary. GPU-heavy Wan and ACE-Step
generation is performed outside the local runner; imported files are consumed
by the relevant stages.

## Current deliverables and verification

The following MP4s were present and inspected with `ffprobe`:

| Output | Dimensions | Duration |
|---|---:|---:|
| `outputs/final/film_vertical_am.mp4` | 1080 × 1920 | 79.8 s |
| `outputs/final/film_vertical_om.mp4` | 1080 × 1920 | 79.8 s |
| `outputs/final/film_horizontal_am.mp4` | 1920 × 1080 | 79.8 s |
| `outputs/final/film_horizontal_om.mp4` | 1920 × 1080 | 79.8 s |

All four files include video and audio streams. Their matching durations are
consistent with the design of one shared shot timing across both languages.
This is a technical check only; it does not assess historical accuracy,
pronunciation, subtitle quality, or audience response.

The storyboard selects Edge TTS for Amharic and Meta MMS-TTS for Afaan Oromo.
The generated project files include narration assets for both languages. The
storyboard points to `outputs/music/score.wav`, but that file is not present.
The renders therefore use `outputs/music/placeholder.wav`, not a selected
ACE-Step score.

## Experiments and observed issues

The experiment notes record a Gemini TTS test that was rejected for robotic
delivery and mispronunciations, as well as a Gemini rate-limit failure. The
project then switched to language-specific narration providers. The notes do
not yet contain the final comparative listening results or a native speaker's
verdict.

The run log records provider errors and rate-limit events among successful and
cached runs. The current media files show that final assembly completed, but
the log alone does not establish that every provider call was successful on its
first attempt.

Caching and shared language timing have been exercised in offline tests with
placeholder assets, according to the experiment notes. The notes explicitly
call for repeating those checks with real assets and recording real narration
durations.

## Ethics, accessibility, and rights considerations

The production plan avoids real faces, likenesses, and cloned voices. Its
illustrative style is intended to distinguish the images from archival
footage. The subject is politically and historically sensitive, so the
storyboard leaves the movement's legacy open rather than presenting a final
verdict. The assembly pipeline burns English subtitles into both aspect ratios
and languages and adds an AI disclosure end card.

Several checks remain open in [`ETHICS.md`](ETHICS.md): native-speaker review,
confirmation of the model versions and licences actually used, and the final
disclosure details for publication. The document notes that MMS-TTS is
non-commercial and that Edge TTS uses Microsoft's public read-aloud service
rather than an official API. These conditions should be considered before
distribution or commercial use.

## Limitations and work remaining

- **Language validation:** Obtain native-speaker review of Amharic and Afaan
  Oromo narration, record corrections, and confirm pronunciation and
  intelligibility in the rendered films.
- **Audience evaluation:** Complete the planned radio-cut and near-final user
  tests. Record dates, participant context, feedback, and storyboard changes in
  `DESIGN.md`.
- **Music:** Select and document a final score, ensure it is available at the
  configured path, and rerender the films if replacing the placeholder.
- **Historical sourcing:** Document the published sources used to check
  historical claims and dates.
- **Cost and performance reporting:** Populate `COSTS.md` from run records and
  provider billing or usage data. The README's zero-cost statement is not
  reconciled with a completed cost table.
- **Operational documentation:** Align the README's provider/setup guidance
  with the current storyboard configuration and confirm setup instructions
  against files present in the repository.

## Conclusion

The project has a working storyboard-driven production workflow and four
technically valid film outputs in the intended language/aspect combinations.
Its strongest architectural choice is separating the editable storyboard from
per-shot generation and deterministic assembly. The next milestone should be
evaluation rather than adding pipeline stages: verify both languages with
native speakers, gather user feedback, finalize the music, and complete the
source, licence, and cost records before public release.

## Project records

- [`DESIGN.md`](DESIGN.md) — audience, creative decisions, and planned user tests
- [`EXPERIMENTS.md`](EXPERIMENTS.md) — model and workflow experiments
- [`FAILURES.md`](FAILURES.md) — recorded technical and provider issues
- [`COSTS.md`](COSTS.md) — cost and latency summary
- [`ETHICS.md`](ETHICS.md) — consent, licensing, and AI disclosure plan
