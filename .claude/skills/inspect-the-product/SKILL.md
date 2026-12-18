---
name: inspect-the-product
description: "User-facing changes where visual or interaction quality matters; skip backend-only changes."
---

# inspect-the-product

## Prerequisites
Runnable product, target journeys and available browser/device tools.

## Agent selection
For delegated work, start `user-simulator` as applicable; skip delegation when direct execution suffices.

## Procedure
1. Open the actual interface at representative viewport sizes.
2. Exercise the main user journey and relevant error states.
3. Inspect layout, typography, responsiveness and accessibility.
4. Check keyboard navigation and feedback where applicable.
5. Capture concrete defects with reproduction steps.
6. Fix or report defects and recheck affected journeys.

## Prevent the default mistake
Do not infer visual quality solely from source or invent screenshots when browser access is unavailable.

## Proof
Observed screenshots or browser traces, reproduction and accessibility checks.

## Stop and report
Stop when critical journeys pass or tools block inspection; report coverage.
