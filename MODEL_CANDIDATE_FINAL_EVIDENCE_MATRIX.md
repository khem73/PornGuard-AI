# Model Candidate Final Evidence Matrix

Date: 20 December 2026

## NotSoSafety Nano (NotSoCompany/notsosafety-vision-nano)

- Repository: `https://huggingface.co/NotSoCompany/notsosafety-vision-nano`
- Pinned revision: `v5.1` (commit `6abd93485426533ea38318e8459ed80584123588` for current README; ONNX release commit `041103cabdb720ba15c9bfb8418ab6b9ae600d43` for v0.9-preview artifacts)
- Artifact (recommended): `onnx/notsosafety-vision-nano.fp16.onnx` (9.7 MiB)
  - LFS OID SHA-256: `f9e924bb8cae21c9fa78466089d74c3bf0f910c804a648dca3bc2111743a165f` (size 10,202,145 bytes)
- Weight licence: Apache-2.0 (weights, ONNX, loader)
- Base model: `timm/convnext_femto.d1_in1k` (Apache-2.0)
- Training data: 514,070 images (248,517 synthetic/rendered + 265,553 real) across e621, Danbooru, Wikimedia Commons, Open Images V7, SOHAS weapons, ISIC, PAD-UFES-20, PMC OA, Wellcome Collection, Met Open Access, Dollar Street, Simuletic, COCO, FairFace, WebSight, ScreenSpot, ChartQAPro, BlenderLore, SCFD
- Excluded: NudeNet dataset, Re-LAION-5B, user images sent to NotSoBot
- Per-image attributions: `CREDITS.jsonl.gz` (CC BY / CC BY-SA / CC0); copyrighted art (e621, Danbooru) never redistributed
- Opt-out: `optout@notsocompany.com`
- Input: 256x256, RGB, letterboxed on (128,128,128), normalized (x/255-0.5)/0.5, NCHW
- Input name: `pixels`; output name: `probs`
- Output semantics: multilabel (sigmoid, independent scores; more than one can be high)
- Labels (4): `vision/sexual/explicit`, `vision/violence/gore`, `vision/sexual/suggestive`, `vision/medium/photo`
- Thresholds: `thresholds.json` with photo/drawn cut-offs per profile (gate/block/strict)
- Evaluation: mean AP 0.8277 (4 labels); safe AI FPR 1.28%; real SFW FPR 1.60%; HAM10000 FPR 0.01%; fairness unseen female FPR 5.82%
- Public benchmarks: UnsafeBench F1 0.2395; VLGuard 0.1700; LlavaGuard 0.4211; BeaverTails-V 0.1360
- Ship gates: not stated as 5/5; v5.1 is the current release
- Known limitations: not for child safety/CSAM; not sole safety layer; public benchmark F1 low
- Rights ledger: weight Apache-2.0 (verified); base Apache-2.0 (verified); dataset provenance documented with per-image attributions (verified); opt-out present (verified); commercial redistribution: Apache-2.0 permits, but per-image CC terms must be honoured (verified at documentation level)
- Status: PRIMARY RESEARCH CANDIDATE (pending real artifact hash verification and runtime test)

## Celarvel NSFW Filter 1.0

- Repository: `https://huggingface.co/Celarvel/Celarvel-NSFW-Filter-1.0`
- Pinned revision: `main` at commit `24f2f47607015b06e3412e0b314bd920fcd3d993` (latest card) / initial release commit `b75233c348d4ecd28e159a7f10b052a84f581545`
- Artifact: `model.onnx` (fp32), `model-fp16.onnx`, `model-int8.onnx` (no published SHA-256 in card; LFS OID available on file page)
- Weight licence: Apache-2.0
- Base model: `timm/mobilenetv4_conv_medium.e500_r256_in1k` (Apache-2.0)
- Training teacher: DINOv2-small (Apache-2.0)
- Training data: Commons/Openverse/Open Images + private set; ATTRIBUTION.csv (1.77 MB) lists every Commons/Openverse/Open Images file with title, author, licence, source page
- Excluded: LAION-derived data; LSPD; Pornography-2k; NudeNet training data
- No images of minors
- Input: up to 1280x720, cell-based 32x32
- Output: 3 classes (safe, borderline, NSFW)
- Evaluation: published on UnsafeBench Sexual, deepghs/nsfw_detect, yiting/NSFWDataset; over-blocking ~27% Reddit photos, ~33% safe anime drawings on deepghs/nsfw_detect
- Known limitations: not for violence/gore/hate; over-blocking on photos/drawings
- Rights ledger: weight Apache-2.0 (verified); base Apache-2.0 (verified); dataset provenance documented at source level but per-file rights require ATTRIBUTION.csv audit (UNCONFIRMED at individual file level); commercial redistribution conditions depend on per-file CC terms (UNCONFIRMED)
- Status: SECONDARY RESEARCH CANDIDATE

## Decision

- PRIMARY RESEARCH CANDIDATE: NotSoSafety Nano (best documented provenance, opt-out, per-image credits, explicit exclusions)
- SECONDARY RESEARCH CANDIDATE: Celarvel NSFW Filter 1.0
- EXPERIMENTAL (rights unresolved): Owen XS
- REJECTED FOR DISTRIBUTION: NudeNet (rights blocked)
- BLOCKED (paid licence required): Desert Ant Labs Moderator
- INSUFFICIENT EVIDENCE: Marqo/KanariKanaru, AdamCodd, OpenNSFW

No candidate is production-approved. No weights downloaded or bundled. Real inference gate remains BLOCKED pending owner authorisation.