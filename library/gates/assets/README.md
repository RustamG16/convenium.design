# Gate S: asset spend

Gate S is a user decision, like Gates A, B and C: nothing in code passes it. It sits in `ss-full-run` and
`ss-abridged` between the design system (or the manifest) and the stage `asset-production`, the first production
phase for `asset-producer` in any ship. No media is generated or bought before it is recorded as approved.

## When it applies

| Source of the media | Gate S |
|---|---|
| Supplied by the client, or already in the project | not needed; rights recorded in the manifest |
| Free source from `library/catalog/assets.md` or `library/catalog/3d.md` (download, no account charge) | not needed; the catalogue row's URL and licence go into the manifest's Rights/provenance column |
| Paid library, licence purchase, or any metered or credit-based generation (Higgsfield, Kling, Meshy, Tripo, an image API, a stock subscription) | **required** |

The two repair ships (`ss-mobile-retrofit`, `ss-mobile-fleet`) have no asset stage: they change layout and
crops, not the media set. A repair that needs new media becomes an abridged run.

## What is recorded

Under `## Generation approval` in the project's `.olympus/05-asset-manifest.md` (the template has the first three
lines; add the others in the project's copy):

```
- Service/model:
- Quantity/time/cost expectation:
- Cost cap (credits or currency, per service):
- Test-round resolution:
- Final resolution:
- Approved by/date:
```

In `run.json` set `"gate_s"` to `not-required`, `pending` or `approved`. In `00-run-plan.md` the production phase lists
the manifest as its input and carries the stop condition "Gate S approved; every produced file recorded in the
manifest". One cap per service: a run that uses two services has two cap lines, and each is spent exactly.

## Where production runs

Approved media is produced in the sibling project `../convenium-mediastudio`, using its own skills (`.agents/skills/studio-blender`, `studio-edit`, `studio-commercial`, `studio-audio-captions`, `studio-qa`; `.claude/skills/spot-writer`). This repo writes the manifest and records Gate S; it does not copy those skills.

## Collaborative runs: one quote per batch

When the owner is present (`unattended: false`), Gate S is passed per batch, not once per run: each paid batch is its
own plan phase (`"paid_batch": true`, agent `asset-producer`, input `05-asset-manifest.md`) whose stop is the quote
and the owner's yes for that batch. Record each batch's quote and approval as its own block under
`## Generation approval`. Quote before every paid batch, owner's yes required.

## Rules for the production phase

1. Nothing external runs before `gate_s` is `approved` and the cost cap is written down. If a service has no cost
   preflight, the manifest says so and the cap is a quantity of jobs instead.
2. The smallest representative batch first, at the test-round resolution (for video, 480p). The full-resolution
   run starts only after the test batch is accepted, and never above the cap.
3. Every produced file is recorded in the manifest row: model, job id, prompt, resolution, cost, rejected-output
   count, alt text, and its role (decorative film, finish sample, product image). Generated media is labelled by
   role and never described as a photograph of a real place, person or product.
4. Rights are not claimed beyond what the source states. A licence that forbids use in a public repository,
   redistribution of the file, or AI training is written into the Rights/provenance column in those words.
5. Binary media stays in the website project (`public/media/`), never in this repository.
6. When the cap would be exceeded, stop, write the question into the run's open-questions file with the
   conservative default, and continue with what is already approved.

Kickoff prompt for the phase: `kickoff-prompt.md` in this folder.
