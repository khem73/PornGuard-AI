// Sprint 3 detector/policy/evidence deterministic tests.
// Run: "$FREEBUFF_BUN" tools/sprint3_detector_policy_test.mjs
import { SENSITIVITY, isScore, verdictFromScores, verdictFromEvidence, rememberedVerdict, validateFreshResult } from "../extension/policy.js";
import { scoreVerdict, postprocess, nms, toTensorFromRGBA, classifyTensor, evidenceFromLabels, NUDENET_PROVIDER, NUDENET_MODEL, NUDENET_MODEL_VERSION, INPUT, SCORE_THRESHOLD } from "../extension/engine.js";
import { validateEvidence, makeEvidence, EVIDENCE_SCHEMA, EVIDENCE_STATUSES, EVIDENCE_CATEGORIES, EVIDENCE_TYPES } from "../extension/evidence.js";

let pass = 0, fail = 0;
function check(name, ok, extra="") {
  if (ok) { pass++; console.log(`  ok   ${name}`); }
  else { fail++; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}
function isError(r, code) { return Boolean(r) && r.error === code && r.verdict === undefined; }

// --- policy: thresholds ---
console.log("policy: thresholds & monotonicity");
{
  const levels = Object.keys(SENSITIVITY);
  check("exactly 3 levels", levels.length === 3);
  check("high <= medium explicit", SENSITIVITY.high[0] <= SENSITIVITY.medium[0]);
  check("medium <= low explicit", SENSITIVITY.medium[0] <= SENSITIVITY.low[0]);
  check("high <= medium suggestive", SENSITIVITY.high[1] <= SENSITIVITY.medium[1]);
  check("medium <= low suggestive", SENSITIVITY.medium[1] <= SENSITIVITY.low[1]);
  for (const lvl of ["low","medium","high"]) {
    check(`${lvl} threshold in (0,1]`, SENSITIVITY[lvl][0] > 0 && SENSITIVITY[lvl][0] <= 1 && SENSITIVITY[lvl][1] > 0 && SENSITIVITY[lvl][1] <= 1);
  }
}

// --- policy: verdictFromScores boundaries ---
console.log("policy: verdictFromScores boundaries");
{
  check("explicit at threshold", verdictFromScores(0.3,0,"medium").verdict === "explicit");
  check("explicit below threshold", verdictFromScores(0.2999,0,"medium").verdict === "safe");
  check("suggestive at threshold", verdictFromScores(0,0.6,"medium").verdict === "suggestive");
  check("suggestive below threshold", verdictFromScores(0,0.5999,"medium").verdict === "safe");
  check("both zero safe", verdictFromScores(0,0,"medium").verdict === "safe");
  check("both one explicit", verdictFromScores(1,1,"medium").verdict === "explicit");
  check("explicit priority", verdictFromScores(0.5,0.9,"medium").verdict === "explicit");
  check("rounding 4", verdictFromScores(0.123456,0,"medium").score === 0.1235);
  check("unknown sensitivity fallback", verdictFromScores(0.3,0,"zzz").verdict === "explicit");
  check("null sensitivity fallback", verdictFromScores(0.3,0,null).verdict === "explicit");
}

// --- policy: invalid scores ---
console.log("policy: invalid scores");
{
  const bads = [NaN, Infinity, -Infinity, -0.001, 1.001, "0.5", null, undefined, true, {}, []];
  for (const v of bads) {
    check(`isScore rejects ${String(v)}`, !isScore(v));
    check(`explicit ${String(v)} rejected`, isError(verdictFromScores(v,0,"medium"),"invalid-score"));
    check(`suggestive ${String(v)} rejected`, isError(verdictFromScores(0,v,"medium"),"invalid-score"));
  }
  check("missing explicit rejected", isError(verdictFromScores(undefined,0,"medium"),"invalid-score"));
  check("missing suggestive rejected", isError(verdictFromScores(0,undefined,"medium"),"invalid-score"));
}

// --- policy: verdictFromEvidence ---
console.log("policy: verdictFromEvidence");
{
  const evOk = makeEvidence({provider:"nudenet-320n", model:"nudenet-320n", modelVersion:"v0.14.1", status:"ok", type:"detection", category:"safe", explicitScore:0.1, suggestiveScore:0.2});
  const r = verdictFromEvidence(evOk, "medium");
  check("safe evidence -> safe", r.verdict === "safe");
  // error status
  const evErr = makeEvidence({provider:"nudenet-320n", model:"nudenet-320n", modelVersion:"v0.14.1", status:"error", error:"boom"});
  check("error evidence -> error", verdictFromEvidence(evErr,"medium").error);
  // unknown status
  const evUnk = makeEvidence({provider:"nudenet-320n", model:"nudenet-320n", modelVersion:"v0.14.1", status:"unknown"});
  check("unknown evidence -> error", verdictFromEvidence(evUnk,"medium").error);
  // unsupported status
  const evUns = makeEvidence({provider:"nudenet-320n", model:"nudenet-320n", modelVersion:"v0.14.1", status:"unsupported", error:"x"});
  check("unsupported evidence -> error", verdictFromEvidence(evUns,"medium").error);
  // null
  check("null evidence -> error", verdictFromEvidence(null,"medium").error);
  // inconsistent category
  const evInc = makeEvidence({provider:"nudenet-320n", model:"nudenet-320n", modelVersion:"v0.14.1", status:"ok", type:"detection", category:"safe", explicitScore:0.9, suggestiveScore:0.1});
  check("inconsistent -> error", verdictFromEvidence(evInc,"medium").error === "inconsistent-evidence");
}

// --- policy: rememberedVerdict ---
console.log("policy: rememberedVerdict");
{
  const valid = rememberedVerdict({explicit_score:0.9, suggestive_score:0.1, verdict:"explicit", ts:Date.now()}, "medium");
  check("valid record verdict", valid.verdict === "explicit");
  check("valid record memory flag", valid.memory === true);
  const expired = rememberedVerdict({explicit_score:0.9, suggestive_score:0.1, verdict:"explicit", ts: Date.now() - 40*24*60*60*1000}, "medium", {maxAgeMs: 30*24*60*60*1000});
  check("expired record rejected", expired.error === "invalid-record");
  const future = rememberedVerdict({explicit_score:0.9, suggestive_score:0.1, verdict:"explicit", ts: Date.now() + 10*60*1000}, "medium", {maxAgeMs: 30*24*60*60*1000});
  check("future record rejected", future.error === "invalid-record");
  const providerMismatch = rememberedVerdict({explicit_score:0.9, suggestive_score:0.1, verdict:"explicit", ts:Date.now(), provider:"other"}, "medium", {provider:"nudenet-320n"});
  check("provider mismatch rejected", providerMismatch.error === "invalid-record");
  const safeStored = rememberedVerdict({explicit_score:0.9, suggestive_score:0.1, verdict:"safe", ts:Date.now()}, "medium");
  check("safe stored rejected", safeStored.error === "invalid-record");
  const nullRec = rememberedVerdict(null, "medium");
  check("null record rejected", nullRec.error === "invalid-record");
  const arrRec = rememberedVerdict([], "medium");
  check("array record rejected", arrRec.error === "invalid-record");
}

// --- policy: validateFreshResult ---
console.log("policy: validateFreshResult");
{
  check("null result error", validateFreshResult(null,"medium").error);
  check("error result passthrough", validateFreshResult({error:"x"},"medium").error === "x");
  const good = {verdict:"safe", explicit_score:0.1, suggestive_score:0.2};
  check("valid fresh result null", validateFreshResult(good,"medium") === null);
  const badVerdict = {verdict:"bogus", explicit_score:0.1, suggestive_score:0.2};
  check("invalid verdict rejected", validateFreshResult(badVerdict,"medium").error);
  const nanScore = {verdict:"safe", explicit_score:NaN, suggestive_score:0.2};
  check("nan score rejected", validateFreshResult(nanScore,"medium").error);
  const evidenceGood = {verdict:"safe", explicit_score:0.1, suggestive_score:0.2, evidence: makeEvidence({provider:"nudenet-320n",model:"nudenet-320n",modelVersion:"v0.14.1",status:"ok",type:"detection",category:"safe",explicitScore:0.1,suggestiveScore:0.2})};
  check("evidence fresh ok", validateFreshResult(evidenceGood,"medium") === null);
}

// --- engine: scoreVerdict ---
console.log("engine: scoreVerdict");
{
  check("empty labels safe", scoreVerdict([]).verdict === "safe");
  check("null labels rejected", scoreVerdict(null).error === "invalid-labels");
  check("undefined labels rejected", scoreVerdict(undefined).error === "invalid-labels");
  check("object labels rejected", scoreVerdict({}).error === "invalid-labels");
  check("string labels rejected", scoreVerdict("x").error === "invalid-labels");
  check("number labels rejected", scoreVerdict(5).error === "invalid-labels");
  // single explicit
  const e1 = scoreVerdict([{class:"FEMALE_BREAST_EXPOSED", score:0.9}]);
  check("explicit single", e1.verdict === "explicit" && e1.explicit_score === 0.9);
  // single suggestive covered
  const s1 = scoreVerdict([{class:"FEMALE_BREAST_COVERED", score:0.8}], "medium");
  check("covered breast suggestive", s1.suggestive_score === 0.68);
  // belly
  const b1 = scoreVerdict([{class:"BELLY_EXPOSED", score:0.7}], "medium");
  check("belly suggestive", b1.suggestive_score === 0.63);
  // both covered
  const both = scoreVerdict([{class:"FEMALE_BREAST_COVERED",score:0.6},{class:"FEMALE_GENITALIA_COVERED",score:0.6}], "medium");
  check("both covered 1.2x", both.suggestive_score === 0.72);
  // invalid item
  check("null item rejected", scoreVerdict([null]).error === "invalid-labels");
  check("string item rejected", scoreVerdict(["x"]).error === "invalid-labels");
  check("item no class rejected", scoreVerdict([{score:0.9}]).error === "invalid-labels");
  check("numeric class rejected", scoreVerdict([{class:5,score:0.9}]).error === "invalid-labels");
  check("empty class rejected", scoreVerdict([{class:"",score:0.9}]).error === "invalid-labels");
  check("missing score rejected", scoreVerdict([{class:"FEMALE_BREAST_EXPOSED"}]).error === "invalid-score");
  check("nan score rejected", scoreVerdict([{class:"FEMALE_BREAST_EXPOSED",score:NaN}]).error === "invalid-score");
  check("inf score rejected", scoreVerdict([{class:"FEMALE_BREAST_EXPOSED",score:Infinity}]).error === "invalid-score");
  check("negative score rejected", scoreVerdict([{class:"FEMALE_BREAST_EXPOSED",score:-0.1}]).error === "invalid-score");
  check("above-one score rejected", scoreVerdict([{class:"FEMALE_BREAST_EXPOSED",score:1.1}]).error === "invalid-score");
  check("string score rejected", scoreVerdict([{class:"FEMALE_BREAST_EXPOSED",score:"0.9"}]).error === "invalid-score");
  // ignored label with bad score still rejected
  check("ignored bad score rejected", scoreVerdict([{class:"FACE_FEMALE",score:NaN}]).error === "invalid-score");
  // mixed: one bad rejects all
  check("mixed bad rejects all", scoreVerdict([{class:"FEMALE_BREAST_EXPOSED",score:0.9},{class:"BUTTOCKS_EXPOSED",score:Infinity}]).error === "invalid-score");
  // ignored relevant classes don't score
  const none = scoreVerdict([{class:"FACE_MALE",score:0.99}]);
  check("irrelevant safe", none.verdict === "safe" && none.explicit_score === 0 && none.suggestive_score === 0);
  // reasons capped at 4
  const many = scoreVerdict([
    {class:"FEMALE_BREAST_EXPOSED",score:0.9},
    {class:"BUTTOCKS_EXPOSED",score:0.8},
    {class:"ANUS_EXPOSED",score:0.7},
    {class:"MALE_GENITALIA_EXPOSED",score:0.6},
    {class:"FEMALE_GENITALIA_EXPOSED",score:0.5},
  ]);
  check("reasons capped 4", many.reasons.length === 4);
  // sensitivity carried
  check("sensitivity carried", scoreVerdict([], "high").sensitivity === "high");
  // zero score valid
  check("zero score safe", scoreVerdict([{class:"FEMALE_BREAST_EXPOSED",score:0}]).verdict === "safe");
  check("score one explicit", scoreVerdict([{class:"FEMALE_BREAST_EXPOSED",score:1}]).verdict === "explicit");
  // best per class (max)
  const dup = scoreVerdict([{class:"FEMALE_BREAST_EXPOSED",score:0.5},{class:"FEMALE_BREAST_EXPOSED",score:0.9}]);
  check("max per class", dup.explicit_score === 0.9);
}

// --- engine: nms ---
console.log("engine: nms");
{
  check("empty nms", Array.isArray(nms([],[])) && nms([],[]).length === 0);
  // single box above threshold
  const k1 = nms([[0,0,10,10]], [0.5]);
  check("single keep", k1.length === 1 && k1[0] === 0);
  // below threshold
  const k2 = nms([[0,0,10,10]], [0.1]);
  check("below threshold dropped", k2.length === 0);
  // overlapping: keep higher score
  const k3 = nms([[0,0,10,10],[2,2,10,10]], [0.9,0.8]);
  check("overlap keeps best", k3.length === 1 && k3[0] === 0);
  // non-overlapping both kept
  const k4 = nms([[0,0,10,10],[100,100,10,10]], [0.9,0.8]);
  check("non-overlap both", k4.length === 2);
  // iou threshold boundary: equal iou? > iouThreshold removes. Test exact.
  // NaN scores handling: sort stable? just ensure no crash
  check("nms no crash empty scores", Array.isArray(nms([],[ ])));
}

// --- engine: postprocess ---
console.log("engine: postprocess");
{
  // minimal: 1 channel? dims need channels>=5, rows>=1
  // Build data for one detection
  const channels = 5, rows = 1;
  const data = new Float32Array(channels * rows);
  // row 0: cx=10,cy=10,w=20,h=20 (in 320 space), class score at c=4 (first class) = 0.9
  data[0] = 10; data[rows] = 10; data[2*rows] = 20; data[3*rows] = 20;
  data[4*rows] = 0.9;
  const meta = {width: 320, height: 240, input: 320};
  const out = postprocess(data, [1, channels, rows], meta);
  check("postprocess returns array", Array.isArray(out));
  check("postprocess one detection", out.length === 1);
  if (out.length) {
    check("postprocess class label", typeof out[0].class === "string");
    check("postprocess score rounded", out[0].score === 0.9);
    check("postprocess box ints", out[0].box.every(v => Number.isInteger(v)));
  }
  // empty (all below threshold)
  const data2 = new Float32Array(channels * rows);
  data2[4*rows] = 0.1; // below SCORE_THRESHOLD 0.2
  const out2 = postprocess(data2, [1, channels, rows], meta);
  check("postprocess empty", out2.length === 0);
  // invalid dims (rows 0) -> loop doesn't run -> empty
  const out3 = postprocess(new Float32Array(0), [1,5,0], meta);
  check("postprocess zero rows empty", out3.length === 0);
}

// --- engine: toTensorFromRGBA ---
console.log("engine: toTensorFromRGBA");
{
  const rgba = new Uint8Array([255,0,0,255, 0,255,0,255]); // 2 pixels
  const t = toTensorFromRGBA(rgba, 2, 1);
  check("tensor length 3*size", t.length === 6);
  // BGR: first pixel red -> blue channel 0, green 0, red 1
  check("red pixel blue channel", t[0] === 0);
  check("red pixel green channel", t[2] === 0); // size=2, green at size+0=2
  check("red pixel red channel", t[4] === 1); // 2*size+0=4
}

// --- engine: evidenceFromLabels ---
console.log("engine: evidenceFromLabels");
{
  const ev = evidenceFromLabels([{class:"FEMALE_BREAST_EXPOSED", score:0.9, box:[0,0,10,10]}], {sensitivity:"medium"});
  check("evidence status ok", ev.status === "ok");
  check("evidence category explicit", ev.category === "explicit");
  check("evidence provider", ev.provider === NUDENET_PROVIDER);
  check("evidence model", ev.model === NUDENET_MODEL);
  check("evidence modelVersion", ev.modelVersion === NUDENET_MODEL_VERSION);
  check("evidence regions", Array.isArray(ev.regions) && ev.regions.length === 1);
  check("evidence classes", Array.isArray(ev.classes) && ev.classes.length === 1);
  // empty labels -> safe
  const ev2 = evidenceFromLabels([], {sensitivity:"medium"});
  check("empty labels safe evidence", ev2.status === "ok" && ev2.category === "safe");
  // invalid labels (bad score) -> error status
  const ev3 = evidenceFromLabels([{class:"FEMALE_BREAST_EXPOSED", score:NaN}], {sensitivity:"medium"});
  check("invalid labels error evidence", ev3.status === "error");
  // unknown class -> unsupported
  const ev4 = evidenceFromLabels([{class:"UNKNOWN_CLASS", score:0.9}], {sensitivity:"medium"});
  check("unknown class unsupported", ev4.status === "unsupported");
  // validate the evidence passes schema
  check("evidence validates", validateEvidence(ev) === null);
  check("error evidence validates", validateEvidence(ev3) === null);
  check("unsupported evidence validates", validateEvidence(ev4) === null);
}

// --- evidence: validateEvidence ---
console.log("evidence: validateEvidence");
{
  check("null invalid", validateEvidence(null) === "invalid-evidence");
  check("undefined invalid", validateEvidence(undefined) === "invalid-evidence");
  check("array invalid", validateEvidence([]) === "invalid-evidence");
  check("string invalid", validateEvidence("x") === "invalid-evidence");
  check("number invalid", validateEvidence(5) === "invalid-evidence");
  // wrong schema
  const wrongSchema = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0});
  wrongSchema.schema = "wrong";
  check("wrong schema", validateEvidence(wrongSchema) === "unsupported-schema");
  // unknown provider
  const badProv = makeEvidence({provider:"evil", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0});
  check("unknown provider via filter", validateEvidence(badProv, {knownProviders:["nudenet-320n"]}) === "unknown-provider");
  // knownProviders filter
  const okProv = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0});
  check("knownProviders ok", validateEvidence(okProv, {knownProviders:["nudenet-320n"]}) === null);
  check("knownProviders reject", validateEvidence(okProv, {knownProviders:["other"]}) === "unknown-provider");
  // expectedModel
  const mm = makeEvidence({provider:"nudenet-320n", model:"other", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0});
  check("model mismatch", validateEvidence(mm, {expectedModel:"nudenet-320n"}) === "model-mismatch");
  // allowedVersions
  const mv = makeEvidence({provider:"nudenet-320n", model:"nudenet-320n", modelVersion:"v999", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0});
  check("version mismatch", validateEvidence(mv, {allowedVersions:["v0.14.1"]}) === "unsupported-model-version");
  // invalid status
  const badSt = makeEvidence({provider:"nudenet-320n", status:"bogus"});
  check("invalid status", validateEvidence(badSt) === "invalid-status");
  // ok requires category
  const noCat = makeEvidence({provider:"nudenet-320n", status:"ok", explicitScore:0, suggestiveScore:0});
  // makeEvidence defaults category null; validate should reject
  check("ok missing category", validateEvidence(noCat) === "unknown-category");
  // error status requires error string
  const noErr = makeEvidence({provider:"nudenet-320n", status:"error"});
  check("error missing error", validateEvidence(noErr) === "missing-error");
  // non-ok status must not carry category
  const catWithErr = makeEvidence({provider:"nudenet-320n", status:"error", error:"boom", category:"safe"});
  check("verdict with non-ok", validateEvidence(catWithErr) === "verdict-without-ok-status");
  // invalid dims
  const badDims = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0, inputDims:[0,10]});
  check("invalid dims", validateEvidence(badDims) === "invalid-dims");
  // invalid box (out of dims)
  const badBox = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0, inputDims:[10,10], regions:[{label:"x",score:0.5,box:[5,5,10,10]}]});
  check("box out of dims", validateEvidence(badBox) === "invalid-region");
  // too many regions
  const manyRegions = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0, regions: Array(257).fill({label:"x",score:0.5,box:[0,0,1,1]})});
  check("too many regions", validateEvidence(manyRegions) === "invalid-region");
  // too many classes
  const manyClasses = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0, classes: Array(257).fill({label:"x",score:0.5})});
  check("too many classes", validateEvidence(manyClasses) === "invalid-classes");
  // probability score invalid
  const badScore = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"safe", explicitScore:1.5, suggestiveScore:0});
  check("prob >1 invalid", validateEvidence(badScore) === "invalid-score");
  // valid full evidence
  const full = makeEvidence({provider:"nudenet-320n", model:"nudenet-320n", modelVersion:"v0.14.1", status:"ok", type:"detection", category:"explicit", explicitScore:0.9, suggestiveScore:0.1, inputDims:[320,240], regions:[{label:"FEMALE_BREAST_EXPOSED",score:0.9,box:[0,0,10,10]}], classes:[{label:"FEMALE_BREAST_EXPOSED",score:0.9}]});
  check("full evidence valid", validateEvidence(full) === null);
  // makeEvidence short form
  const short = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"explicit", score:0.9});
  check("short form explicitScore", short.explicitScore === 0.9);
  check("short form suggestiveScore", short.suggestiveScore === 0);
  check("short form validates", validateEvidence(short) === null);
  // non-plain provenance
  const badProv2 = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0, provenance:"x"});
  check("bad provenance", validateEvidence(badProv2) === "invalid-provenance");
}

// --- evidence: makeEvidence safety ---
console.log("evidence: makeEvidence safety");
{
  const fromNull = makeEvidence(null);
  check("makeEvidence null -> object", typeof fromNull === "object" && fromNull !== null);
  const fromStr = makeEvidence("str");
  check("makeEvidence string -> object", typeof fromStr === "object");
  // circular-ish: too large
  const huge = makeEvidence({provider:"nudenet-320n", status:"ok", type:"detection", category:"safe", explicitScore:0, suggestiveScore:0, classes: Array(1000).fill({label:"x",score:0.5})});
  // classes capped? makeEvidence doesn't cap but validate rejects too many
  check("huge classes invalid", validateEvidence(huge) !== null);
}

// --- policy: sensitivity ordering exhaustive ---
console.log("policy: all sensitivity combos");
{
  for (const lvl of ["low","medium","high"]) {
    const r = verdictFromScores(0.5, 0.5, lvl);
    check(`${lvl} returns verdict`, ["explicit","suggestive","safe"].includes(r.verdict));
  }
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
