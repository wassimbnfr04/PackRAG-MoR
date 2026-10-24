# ADR-009: General assistant with optional external expertise

Date: 2026-10-18, Africa/Casablanca.

Status: Owner-directed requirements accepted; implementation and validation pending.

## Context

The owner clarified that PackRAG must be a usable small-model assistant without
installed knowledge packs. Installing a pack adds external domain information
without replacing the model weights. Core product features must apply across
domains, rather than exposing legal-domain jurisdiction/date controls globally.

The accepted M4 baseline implements a different, strict evidence-only product:
ProductSession.ask and PackRag.ask return NO_ACTIVE_PACK before model invocation;
the Python runtime does the same. Their prompts and output contracts require
verified evidence and citations. This is an application constraint, not evidence
that the underlying model cannot converse. Merely deleting the early return would
leave incompatible prompt, asset, output-validation and provenance contracts.

## Decision

1. Normal conversation must work with no installed or active pack. It requires
   the generator and official template, not Granite encoder/tokenizer assets.
2. Ordinary conversation remains usable when packs are active. A greeting or an
   unrelated question must not require retrieval success or fabricated citations.
3. Relevant verified pack knowledge augments the model. Citations refer only to
   evidence actually retrieved and used; model-only answers have no pack authority.
4. A retrieval miss may permit an explicitly identifiable general-model answer.
   If the user explicitly asks what a particular pack/manual says, missing support
   must be disclosed rather than silently replaced with an attributed guess.
5. Jurisdiction, as-of date and current-law are not mandatory core chat controls
   or query fields. Domain-specific metadata belongs to the pack; a new generic
   query/profile contract must replace the global legal assumptions.
6. Existing verified archive/signature/registry integrity and evidence ownership
   remain required for pack use. Existing historical experiments remain immutable.
7. Keep the exact prior v1.3 evidence-only baseline reproducible. Introduce an
   explicit revised contract, with separate general-chat and grounded-output
   validation. Do not label an untested routing or prompt change as accepted.

## Required acceptance before completion

- Host unit/interface tests for general-chat prompts, immutable request identity,
  reasoning removal, cancellation, model-only provenance and no fake citations.
- Integration: no-pack chat without encoder assets; relevant-pack augmentation;
  irrelevant-pack general conversation; source-specific unsupported question;
  corrupted/unsigned pack rejection; deactivate/remove retains general chat.
- Actual model checks on the integrated Android/desktop path, including greetings
  and ordinary questions. Mocks and NO_ACTIVE_PACK zero-emission tests do not
  establish actual conversation. Native/API regression and required UI smoke.
- General conversation without/with an unrelated pack must not degrade because
  of routing. Evaluate domain benefit against the same model genuinely answering
  without a pack, not a baseline that is forced to abstain.
- Preserve old results; record new outputs in fresh versioned locations. No
  phone, model or benchmark experiment was run when writing this ADR.

## Evaluation

Compare model-only, supplied gold context, and actual retrieval with the same
checkpoint/questions and declared generation budgets. Add irrelevant-pack and
missing-information cases. Report retrieval recall, selected-context coverage,
answer correctness/completeness, unsupported claims, and physical resource/time
costs separately. Published model benchmarks are not PackRAG retrieval scores.

The M4 baseline stays accepted only within its recorded strict-grounded scope.
It does not satisfy these revised product requirements until the new gates pass.
