# Product

## Register

product

## Users

Field researchers, conservation biologists, and wildlife rangers working with
elephant populations. They are often non-technical, working from photo sets
collected in the field, and need to answer one question quickly: *have we seen
this individual before?* Their context is a laptop in a camp or office, reviewing
images between field sessions. They value certainty and traceability over flash.

## Product Purpose

A re-identification workbench for elephants. The user uploads a photo; the tool
detects every elephant in it (YOLOv12), and lets the user click any individual to
either **enroll** it under a name/label or **search** it against everything
enrolled so far, returning ranked matches with similarity scores. Feature vectors
come from the `conservationxlabs/miewid-msv3` wildlife re-ID model. Success looks
like: a researcher confidently confirms or rejects a match in seconds, with the
evidence (the matched photo + score) visible, not hidden behind a black box.

## Brand Personality

Grounded, studied, trustworthy — the voice of a well-kept field journal. Three
words: **observant, earthy, exact.** It should feel like a naturalist's logbook
that happens to run a neural network: warm and tactile in surface, precise and
unembellished in its data. Never clinical-cold, never consumer-app-playful.

## Anti-references

- Generic AI-SaaS dashboards: cream/beige body backgrounds, purple gradients, glassmorphism, hero-metric cards.
- Tiny uppercase tracked eyebrows over every section; numbered `01 / 02` scaffolding.
- "Smart"/magic-AI framing that hides the score. The number is the product; show it plainly.
- Sterile lab-software grey-on-grey with no point of view.

## Design Principles

- **Show the evidence.** Every match displays its photo, label, and exact score. No hidden confidence, no "trust me."
- **The number is sacred.** Similarity scores are typeset in mono, precise, never rounded into vagueness.
- **Tactile surface, exact data.** Warmth lives in the paper-grain surface, clay accent, and serif display; the data itself stays crisp and quiet.
- **One clear next action.** At each step (upload → detect → click → label/search) the primary move is obvious and unambiguous.
- **Calm under uncertainty.** Empty states, no-detections, and low-confidence results are first-class, not afterthoughts.

## Accessibility & Inclusion

Target WCAG 2.1 AA. Body and placeholder text ≥4.5:1 against the warm surface;
score/label text on colored chips verified for contrast. Full keyboard operation
of the detect→click→action flow (boxes are focusable buttons). All motion has a
`prefers-reduced-motion` alternative. Score is never communicated by color alone —
always paired with the numeric value and a label.
