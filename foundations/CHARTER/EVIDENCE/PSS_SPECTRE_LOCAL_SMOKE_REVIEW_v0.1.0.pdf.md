# PSS_SPECTRE_LOCAL_SMOKE_REVIEW_v0.1.0

Historical PDF text extraction; original page layout is not reproduced.

## Page 1

PSS-SPECTRE / IMPLEMENTATION EVIDENCE
Local smoke check
Layer 1 and Layer 2
Review date: November 4, 2026 (America/New_York)
Based on the attached receipt, supplied console output and previously reviewed source.
PASS within the recorded implementation scope
The supplied records are consistent with a successful local smoke check. The numerical block reports
Layer 1 fitting invented examples. A separate check connects Layer 1 to Layer 2 using fresh,
untrained weights. No chemical ranking improvement is established.
Reported synthetic learning results
The console reports 6.937983199997689 seconds (about 6.94 seconds) for the three-model Layer 1
demonstration and its associated checks. This is not the measured runtime of a complete Layer 2
scientific experiment.
Model
Parameters
Initial loss
Final loss
Strict
preferences
DeepSets
compatibility
176,032
0.69250524
6.57257 × 10-33
2 / 2
Low-rank
reference
136,064
0.67678428
0.000287026
2 / 2
Structure-only
control
524,545
0.69314724
0.693147182
1 / 2
What the attached receipt records
Dependencies
Explicit scope flags
NumPy 2.3.5
RDKit 2026.3.3
PyTorch 2.10.0+cpu
status: PASS
native_qualification: false
real_learned_ranking: false
real_model_training: false
Preserve the existing smoke-001 run folder. The receipt records synthetic Layer 1 fitting; its false real_model_training flag
distinguishes that exercise from training a chemical predictor.
PSS-SPECTRE | Local implementation smoke | Review v0.1.0
1 / 4


## Page 2

Interpretation and next step
1. Two valid checks, with different responsibilities
The Layer 1 demo fits opposite candidate preferences to two invented signals and anonymous one-hot
structural vectors. Both interaction models learned the required switch on those training examples. The
separate Layer 2 wire fixture constructs a new untrained DeepSets model, uses ethanol/dimethyl ether
representations and invented spectra, and exercises the scorecard, integration and capture interfaces.
[3, 4]
The supplied output does not show the successfully fitted synthetic checkpoints being passed through
Layer 2. It reports trainability in one exercise and interface compatibility in the other. The very small
DeepSets training loss supplies no held-out chemical accuracy or calibrated confidence.
2. The structure-only result is expected
A structure-only scorer must assign the same candidate scores under both spectra. Let Δ = s(A) - s(B).
For the balanced opposite-label pair in this fixture, its average pairwise logistic loss is:
L(Δ) = ½ log(1 + e-Δ) + ½ log(1 + eΔ) ≥ log 2
log 2 ≈ 0.69314718056
The reported 0.69314718246 is consistent with that minimum at the displayed precision. A small
remaining preference can satisfy one direction and fail the other without producing an exact tie. The
control is behaving as expected; its 1/2 result is not evidence of a broken implementation. The loss uses
the softplus form documented by PyTorch. [5]
3. Keep the census claim separate
The accompanying message says that zero complete validation/test candidate pools survive the current
rules. The attached receipt contains no census results, admission predicates or roster commitments, so
that count is not independently established here. The public MassSpecGym repository describes the
benchmark; it cannot verify SPECTRE-specific filtering counts. [6]
Eligible molecules and complete admissible pools are different units. Earlier reports of five validation and
four test molecules could coexist with zero complete pools if other pool members fail admission. The
actual census and its rules must resolve that question.
4. The next scientific milestone
Reconcile the actual learner-domain census, establish complete independent candidate tasks, train and
freeze real-data models, then evaluate the fixed Layer 2 rule with graph-only, structure-only and
matched spectrum-replacement controls. Do not silently discard inadmissible candidates to make a pool
appear complete.
Advancement remains unchanged: expanded MRR@25 > 5/7; all twenty X4/X14 guards; complete evidence; no fallback.
The smoke record does not qualify the governed Windows 2 GiB / 900-second experiment or resolve p023 applicability.
PSS-SPECTRE | Local implementation smoke | Review v0.1.0
2 / 4


## Page 3

Receipt, attribution and references
Attached receipt - full content
{
  "dependency_versions": {
    "numpy": "2.3.5",
    "rdkit": "2026.3.3",
    "torch": "2.10.0+cpu"
  },
  "native_qualification": false,
  "real_learned_ranking": false,
  "real_model_training": false,
  "scope": "INVENTED_SPECTRA_AND_SYNTHETIC_LAYER1_FIT",
  "status": "PASS"
}
Uploaded file: LOCAL_SMOKE_RECEIPT(1).json
Size: 282 bytes
SHA-256:
0ab65c162bd1131eb84fbd59ac3f9690b3501229059972aae1fe0b7fb322e7bc
Reported Windows record location
D:\PSS-SPECTRE\research\learned_layers_v0_1_0\runs\smoke-001\
LOCAL_SMOKE_RECEIPT.json
The Windows location is supplied by the user. The receipt itself contains no operating-system or Python identity, elapsed
time, source/checkpoint commitments, peak-memory measurement or detailed model scores. That limits independent
attribution; it does not invalidate the reported local check.
Sources and review boundaries
[1] Attached receipt, reproduced above. Identity verified from the uploaded bytes.
[2] User-supplied console excerpt, transcribed on page 4. The console was pasted into chat; no console-file hash was supplied.
[3] Previously reviewed Layer 1 v0.1.1 source: ssc2/demo.py, models.py and training.py. Synthetic data, fitting, loss and scope inspected
without execution.
[4] Previously reviewed Layer 2 v0.1.0 source: tests/wire_smoke.py. Fresh untrained model and interface path inspected without execution.
[5] PyTorch 2.10 Softplus documentation: docs.pytorch.org/docs/2.10/generated/torch.nn.Softplus.html
[6] Official MassSpecGym repository: github.com/pluskal-lab/MassSpecGym
[7] PyTorch numerical-accuracy guidance: docs.pytorch.org/docs/2.10/notes/numerical_accuracy.html. Results need not be bitwise identical
across platforms; this does not diagnose a cause for any particular difference.
Review activity: receipt reading, source inspection, arithmetic interpretation and public documentation lookup. No project
functions, tests, fitting, molecular scoring, private captures or Windows execution occurred during this review.
PSS-SPECTRE | Local implementation smoke | Review v0.1.0
3 / 4


## Page 4

Supplied console values
Formatted transcription of the user-supplied values. These were not recomputed during this review.
{
  "status": "COMPLETE_IMPLEMENTATION_CHECK_NOT_CHEMICAL_VALIDATION",
  "elapsed_seconds": 6.937983199997689,
  "models": {
    "DeepSetsCompatibility": {
      "parameters": 176032,
      "initial_loss": 0.6925052404403687,
      "final_loss": 6.572570216427457e-33,
      "reciprocal": {
        "status": "COMPLETE",
        "context_status": "SYNTHETIC_FIXED_IDENTICAL_CONTEXT_NOT_ACQUISITION_EVIDENCE",
        "context_status_source": "CALLER_PROVIDED_NOT_INFERRED",
        "ra_prefers_a": true,
        "rb_prefers_b": true,
        "strict_pass_count": 2,
        "strict_pass_both": true,
        "tie_count": 0,
        "ra_tied": false,
        "rb_tied": false,
        "same_candidate_scores_across_spectra": false
      }
    },
    "LowRankReference": {
      "parameters": 136064,
      "initial_loss": 0.6767842769622803,
      "final_loss": 0.0002870262833312154,
      "reciprocal": {
        "status": "COMPLETE",
        "context_status": "SYNTHETIC_FIXED_IDENTICAL_CONTEXT_NOT_ACQUISITION_EVIDENCE",
        "context_status_source": "CALLER_PROVIDED_NOT_INFERRED",
        "ra_prefers_a": true,
        "rb_prefers_b": true,
        "strict_pass_count": 2,
        "strict_pass_both": true,
        "tie_count": 0,
        "ra_tied": false,
        "rb_tied": false,
        "same_candidate_scores_across_spectra": false
      }
    },
    "StructureOnlyControl": {
      "parameters": 524545,
      "initial_loss": 0.6931472420692444,
      "final_loss": 0.6931471824645996,
      "reciprocal": {
        "status": "COMPLETE",
        "context_status": "SYNTHETIC_FIXED_IDENTICAL_CONTEXT_NOT_ACQUISITION_EVIDENCE",
        "context_status_source": "CALLER_PROVIDED_NOT_INFERRED",
        "ra_prefers_a": true,
        "rb_prefers_b": false,
        "strict_pass_count": 1,
        "strict_pass_both": false,
        "tie_count": 0,
        "ra_tied": false,
        "rb_tied": false,
        "same_candidate_scores_across_spectra": true
      }
    }
  }
}
Separate reported interface output:
Layer 1 v0.1.1 wire smoke: PASS
(untrained weights, invented spectra and donor context)
PSS-SPECTRE | Local implementation smoke | Review v0.1.0
4 / 4

