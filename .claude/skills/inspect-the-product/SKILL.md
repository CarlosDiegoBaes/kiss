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
2. Complete the actual end-to-end user journeys, including empty, loading, error, recovery and persistence states where relevant.
3. Assess purposeful design, hierarchy, typography, consistency, responsiveness and accessibility in the rendered result; inspect interaction detail and usability beyond merely passing functional checks.
4. Check keyboard navigation, feedback, clarity and realistic data where applicable. Compare credible alternatives if a material design weakness remains.
5. Capture concrete defects and product-quality shortcomings with reproduction steps or visual evidence.
6. Refine meaningful weaknesses within authorized scope, then recheck affected journeys and appearance; do not introduce decorative or unrelated complexity.

## Prevent the default mistake
Do not infer visual quality solely from source or invent screenshots when browser access is unavailable.

## Proof
Observed screenshots or browser traces, reproduction and accessibility checks.

## Stop and report
Stop when critical journeys pass and material visual, interaction and accessibility shortcomings are resolved, or actual constraints block further improvement. Report coverage and remaining quality gaps; never call an uninspected product polished.
