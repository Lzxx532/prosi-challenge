# ProSI challenge website

Independent English challenge website for Proactive Speech Interaction. Static HTML, CSS, and JavaScript; no dataset workbench, API keys, external model calls, or production services required.

## Edit and build

- `content.json`: headline, conference text, schedule, resource links, and the organising team. Set a resource's `url` to enable its link; `null` displays “To be announced”.
- `build.py`: page structure and concise task definitions.
- `dist/examples.json`: three audio examples with Chinese transcripts, English translations and context. The `overview` fields describe the illustrated stories above them.
- `dist/styles.css`, `dist/app.js`: appearance and interactions.

The final header link, Data Download, leads to the Dataset resource. Set that resource’s `url` in `content.json` to enable the Download dataset button; until then it remains disabled.

Run `python build.py` then `python check_site.py`. Serve locally with `python preview.py`.

The Organising Team section lists ten members, with Thomas Hain after Min Zhang and before Baotian Hu, with names, affiliations and email links. Zhenyu Liu appears immediately before Bo Chen and Tianxiang Cao from Central Media Technology Institute, Huawei, followed by Zexian Liu; their cards use initials without photographs. The other eight portraits are stored in `dist/assets/team/`. Zhenyu Liu and Zexian Liu use the supplied photographs. Update `organising_team` in `content.json` to change a portrait or profile. Data sizes and release milestones are identified as planned. The challenge title follows the website brief; the task definitions and metrics follow ASLI_challenge.pdf. Stories use descriptive titles, and tasks use their full names without level codes.

## GitHub Pages

1. Push this directory to a dedicated GitHub repository on branch `main`.
2. In Settings → Pages → Build and deployment, choose **GitHub Actions**.
3. The `Deploy ProSI to GitHub Pages` workflow builds, checks, and deploys `dist/` on each push. The deployment job reports the live URL.

No absolute asset paths are used: the website works on both `https://OWNER.github.io/REPO/` and a custom domain. No secret is required by the workflow.

The website includes a newly synthesized birthday example and two original benchmark recordings. System responses are written examples and are not mixed into the audio. The full benchmark and proposal PDF are not included. Local source records and previous drafts remain under `reference/`, excluded from Git and the website package.

## Sources and examples

- Conference information and styling reference: https://2027.ieeeasli.org/ and https://2027.ieeeasli.org/call-for-challenge-proposals/ (consulted 2026-12-02).
- The ASLI website’s navy `#002855`, IEEE blue `#00629b`, white masthead, navy navigation, dark banner, and blue–cyan ribbon artwork inform the design. The original vector background is `dist/assets/conference-waves.svg`. Teal `#007e83` distinguishes system speech. Roboto and Open Sans match the conference typography.
- ASLI logo: https://2027.ieeeasli.org/wp-content/uploads/sites/9/2026/08/asli-2027-logo.jpg (links to the conference; it is not a ProSI ownership mark).
- “A birthday surprise” adapts the setting of backchannel V2 sample 266 with more conversational wording, approved by the user. Its Mandarin audio was newly synthesized with Qwen3-TTS; the original benchmark sample is untouched. A local pause operator extends the quiet gap after that sentence to 0.9 seconds. The highlighted pause follows “都这么多年了，他们居然还记得我爱吃这个” and precedes the continuation about making a wish. The player offers a shortcut to hear that moment in context.
- “Rehearsing a talk” and “A suspicious email at work” develop the two scenarios in the challenge proposal. The rehearsal includes the user's prior request for hints; the email example shows an interruption before a password is entered.
- The support recording is V2 sample 1048, choosing between two games. The intervention recording is V2 sample 7, about to drive after drinking. These are separate benchmark examples of the behaviors introduced in the overview.
- English transcripts are editorial translations of the recorded Chinese. Example system responses are illustrative, not scored model outputs.

## Story illustrations

The overview illustrations in `dist/assets/stories/` were generated with the built-in image_gen tool for this website. `illustration-prompts.json` records the final prompts, including the birthday edit saved as `birthday-story.png`. Each story has a schematic user/system timeline on a shared clock, showing when the system speaks and how the user continues. These are timing illustrations rather than measured audio traces.

The masthead uses the supplied horizontal ProSI logo, `dist/assets/ProSI主动语音交互徽标-1.png`, at responsive sizes. The original vector mark, `dist/assets/prosi-mark.svg`, remains the browser icon. The conference remains a separate link with the ASLI and IEEE logos; there is no conference title strip.
IEEE logo asset source: https://2027.ieeeasli.org/wp-content/uploads/sites/9/2025/04/ie3_logo.png (downloaded unchanged from the conference website).

Chinese transcripts use a local Noto Sans SC subset; its license is included in `dist/assets/NotoSansSC-OFL.txt`. Regenerate the subset if adding new Chinese characters.

## Organising team portraits

Member names, titles, affiliations and emails follow the supplied organiser list. Portraits come from the corresponding institutional or personal profile, or were supplied directly for Zhenyu Liu and Zexian Liu. Provenance is recorded in `dist/assets/team/sources.json`. Portraits are separate from the website source-code license. Missing photos remain initials until supplied.

## Affiliation order

The multi-institution affiliation review is recorded in `affiliation-sources.json`. Haizhou Li and Zhengjun Yue follow explicitly ordered biography paragraphs. For the other members, the record distinguishes personal-profile evidence from institutional announcements and author affiliations; it does not treat employment chronology as a preferred affiliation order. Only the supplied institutions are displayed.

## Scientific committee

The Scientific Committee section follows the Organising Team and has its own navigation link. Its nine members, titles, affiliations, order and paper-review description follow the supplied committee list; the user confirmed the corrected name Rohan Kumar Das. Edit `scientific_committee` in `content.json` to update it. Both sections use the same portrait cards, typography and responsive layout. Committee portraits come from the members' personal or institutional profiles, with provenance in `dist/assets/team/sources.json`.
