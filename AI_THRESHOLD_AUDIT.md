# AI Threshold Audit

**Project:** PornGuard AI
**Sprint:** 32
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Threshold definitions

Source: extension/notsosafety_policy.js

### Sensitivity to profile mapping

| Sensitivity | Profile |
|---|---|
| low | strict |
| medium | block (default) |
| high | gate |

### Explicit thresholds (per profile, per photo/drawn branch)

| Profile | Photo threshold | Drawn threshold |
|---|---|---|
| gate | 0.09884938597679138 | 0.8891733884811401 |
| block | 0.42550554871559143 | 0.9389947652816772 |
| strict | 0.9139915108680725 | 0.9747573137283325 |

### Other thresholds

- Suggestive threshold: 0.9313977360725403 (fixed, all profiles)
- Photo cut: 0.5 (photoScore >= 0.5 → photo branch)
- Violence threshold: 0.8652719855308533 (defined but not used in verdict; violenceFlagged always false)

## 2. Decision logic

1. Compute photoScore (vision/medium/photo label score).
2. If photoScore >= 0.5, use photo threshold; else use drawn threshold.
3. If explicitScore >= threshold → verdict "explicit".
4. Else if suggestiveScore >= 0.9313977360725403 → verdict "suggestive".
5. Else → verdict "safe".

## 3. Audit findings

### 3.1 Threshold source

Thresholds originate from the NotSoSafety model provider metadata, not from project-specific tuning. They are baked into notsosafety_policy.js as constants. No comparative evaluation was performed to validate them on project data.

### 3.2 Photo/drawn distinction

The threshold changes based on whether the image is a photo (photoScore >= 0.5) or drawn. This is a reasonable design: drawn content (illustrations) may need a higher threshold. However, the photo cut (0.5) is arbitrary and not validated.

### 3.3 Violence threshold unused

NOTSOSAFETY_VIOLENCE_THRESHOLD is defined but the verdict logic sets violenceFlagged = false always. This means violence is never flagged. This is a potential gap: if the model outputs a high violence score, it is ignored. However, the model's violence label (vision/violence/gore) is present in scores but not used in the verdict decision.

### 3.4 Threshold consistency

- The "block" profile (default, medium sensitivity) uses drawn threshold 0.939 and photo threshold 0.426. These are high thresholds, meaning few images will be flagged as explicit. This is conservative (low false positives, potentially high false negatives).
- The "gate" profile (high sensitivity) uses lower thresholds (drawn 0.889, photo 0.099), flagging more images.
- The "strict" profile (low sensitivity) uses the highest thresholds (drawn 0.975, photo 0.914).

### 3.5 No threshold tuning evidence

No evidence exists that these thresholds were tuned on a labelled dataset. They appear to be provider-supplied defaults. Their effectiveness on real-world adult content is not established.

## 4. Recommendations

- The violence threshold should either be used or removed to avoid confusion.
- Thresholds should be validated against a labelled evaluation set before any accuracy claim.
- The photo cut (0.5) should be documented as a heuristic, not a validated classifier.

## 5. Conclusion

Thresholds are consistently applied and well-structured (per-profile, photo/drawn distinction). Their optimality is not established. The violence threshold is defined but unused, which is a minor gap. No threshold changes were made in this sprint.