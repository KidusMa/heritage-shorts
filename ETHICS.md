# Ethics, consent, licences and labelling

## 1. Subject and sensitivity
The film, "Questions Worth Asking", is about the Ethiopian Student Movement (1960s to 1973). The movement's legacy is contested: it is credited with helping end the imperial order, and many of its members later led or fought the Derg. The film therefore states only events supported by published sources (the 1965 "Land to the Tiller" march, the 1966 "Is poverty a crime?" protest, state repression, the 1972-73 Wollo famine) and does not claim to settle the debate over what followed. The final line leaves the question open.

## 2. Consent record
- **No real person's face, likeness or voice appears or is voiced in the film.**
- Students are anonymous figures shown from behind or in silhouette. No historical figure (emperor, student leaders or others) is depicted.
- Narration uses preset synthetic voices (`am-ET-MekdesNeural`, Meta MMS-TTS Oromo `[FILL: and Gemini voice Kore if any Gemini audio remains in the final cut]`). No voice is cloned and no real person's recorded voice is used.
- No living person is quoted. Names of historical individuals do not appear in the narration. `[FILL: update if that changes]`
- Real people I consulted: `[FILL: name or relationship, date, what they reviewed (e.g. native-speaker check of the Amharic and Oromo text), and that they agreed]`. They are not shown or voiced.

## 3. Style choice
Images are deliberately painted illustration (gouache style), not photorealistic, so they cannot be mistaken for archival footage of real events. Styles are described by qualities (warm, grainy, hand-painted), not by naming living artists.

## 4. Licences and terms
| Tool / model | Used for | Licence or terms | Note |
|---|---|---|---|
| FLUX.1 schnell (Cloudflare Workers AI) | Keyframes | Apache 2.0 (weights); Cloudflare terms for the API | `[FILL: confirm the exact model id in .env]` |
| Gemini TTS | First Amharic and Oromo narration test | Google Gemini API terms | Free-tier data may be used by Google; only public historical text was sent |
| edge-tts (Microsoft neural voice) | Amharic narration | Uses Microsoft's public read-aloud service, not an official API; no licence file for outputs | Fine for this challenge, could stop working; disclosed in the report |
| Meta MMS-TTS (`facebook/mms-tts-orm`) | Oromo narration | CC-BY-NC 4.0 (non-commercial) | Credit Meta; non-commercial use only |
| ACE-Step 1.5 | Score | MIT; outputs usable commercially | `[FILL: if used]` |
| Wan 2.2 TI2V-5B | Moving shots | Apache 2.0 | `[FILL: if used]` |
| FFmpeg | Assembly | LGPL/GPL depending on build | Not redistributed |
| Python libraries (requests, jsonschema, python-dotenv, edge-tts, torch, transformers) | Pipeline | Their respective open-source licences | |
| AI coding and writing assistant (Claude) | Wrote pipeline code and the first drafts of the storyboard, narration text and these documents | Anthropic terms | Disclosed here and in the report; I reviewed and tested the output |

## 5. Language and translation
The Amharic and Afaan Oromo narration was drafted with an AI assistant and `[FILL: reviewed by a native speaker (who, when) / not yet reviewed]`. Corrections made after review are recorded in DESIGN.md. Ethiopian and Gregorian calendars differ by 7-8 years, so the narration uses relative phrases ("sixty years ago") rather than numerals.

## 6. Private data
Only the public storyboard text and generic image prompts were sent to hosted free-tier services. No private family details, photos or recordings were used.

## 7. Labelling plan
- Both exports of each language version end with a 3 s end card: "Made with AI. Story, images, voice and music generated with AI."
- The public post switches on the platform's AI-content label `[FILL: platform]`.
- No watermarks or provenance metadata (SynthID, C2PA) are removed.
- The post describes the history as an artistic retelling based on published sources, not archival footage.