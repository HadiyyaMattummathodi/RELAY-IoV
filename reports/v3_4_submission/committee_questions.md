# Committee questions and concise answers

## What is the project doing?

It diagnoses a vehicle-network monitoring window using telemetry and checks the evidence through separate review roles. It records how the result was produced and compares the methods on the same cases.

## Are there four different AI models?

No. One local Qwen3 4B Instruct model is called with different role prompts and evidence views. The fitted telemetry classifiers are separate supervised components.

## Why are agents not fine-tuned?

Fine-tuning is not required to give a pretrained model a role, an output contract and tools. In this implementation the learned classifiers supply labels; the pretrained reviewers check structured evidence and can control one inspection. Whether this helps is tested through ablations rather than assumed.

## Can telemetry alone be enough?

Yes. It is the main baseline and may be the best choice when accuracy and low latency matter most. If multi-agent review does not beat it, the report says that. The project tests the additional role of review rather than assuming it must win.

## Which agent chooses the final label?

The selected trained classifier owns the label. Reviewers can request a raw inspection, which may switch to the detailed classifier. A whole missing evidence family causes explicit abstention. Descriptive congestion/link flags do not veto a label.

## Which machine-learning algorithm supplies the label?

The supplied summary and detailed classifiers are scikit-learn histogram-based gradient-boosted trees. They were fitted on training telemetry and selected using development validation. The summary model uses aggregate features; the detailed model also uses features from actual raw samples. This supervised classifier is separate from the Qwen reviewers.

## Why can four roles produce only three model calls?

The forwarding specialist, network specialist and auditor run on a normal complete-evidence review. The coordinator is called only when a supported inspection trigger exists. Four available roles do not imply four mandatory calls for every case.

## Is deterministic evidence review just a set of classification rules?

No. It still uses the trained summary and detailed classifiers. The decision to inspect is deterministic, and no language-model reviewer is called.

## Why use validation cases in the dashboard?

Validation cases are for development and repeated demonstrations. The final evaluation stays separate so repeated demonstrations do not lead to tuning against its outcomes.

## Does 100% claim acceptance mean perfect reasoning?

No. The allowed options and required citations are constrained by measured evidence. Acceptance measures compliance with those checks, not unrestricted reasoning or the truth of every sentence the model generates.

## What does the raw inspection actually see?

Existing queue, RSSI and mobility samples and derived features. There is no authenticated packet-level forwarding timeline in this dataset.

## What if the coordinator never inspects?

Then that experiment provides no observed benefit from coordinator-led inspection. The tool path is exercised in controlled software tests; its empirical usefulness depends on real recorded model decisions and outcomes.

## Why show false accusations and malicious recall together?

Avoiding an accusation can also miss an attack. Coverage and failures help distinguish a better diagnosis from a method that simply abstains or fails more often.

## Why three seeds?

They repeat stochastic model execution on the same cases. They measure observed stability; they do not triple the number of independent network cases. The live demonstration uses seed 42 internally.

## Is a 95% macro-F1 a 95% probability each answer is correct?

No. Macro-F1 averages per-class precision/recall balance. Per-case correctness, classifier margin and calibrated probability are different quantities.

## Why is the fixed-threshold six-class result N/A?

That simple baseline predicts a grouped benign or malicious outcome, or insufficient evidence when the forwarding ratio is unavailable or invalid. Its grouped metrics are meaningful; inventing six-class predictions would make the comparison misleading.

## Is the test completely untouched?

The final selection excludes recorded prior selections and exposures, development sessions and duplicate telemetry before scoring. We can establish previously unscored status within recorded project history, not certify unrecorded external experiments.

## Can this run without an A100?

Yes. The supplied telemetry models run on CPU, and the local quantized language model runs through Ollama on the laptop's available hardware. Additional A100 training is not part of this release's completion steps.

## Is the dashboard connected to a real vehicle?

No. It analyses supplied synthetic monitoring windows. Live analysis runs the inference now; recorded analysis displays a saved execution. Real-network deployment is outside the evaluated scope.

## Is the project perfect or production ready?

The release has specified verification and reproducible evaluation. Synthetic data, model limitations, runtime environments and undiscovered bugs remain possible. The evidence supports the measured prototype, not a universal guarantee.
