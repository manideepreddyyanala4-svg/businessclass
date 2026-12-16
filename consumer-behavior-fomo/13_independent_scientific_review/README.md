# 13 · Independent scientific review and human-behaviour knowledge base

Two independent reviews of the countdown-history classroom simulation, made **before** any data expansion. No questionnaire responses were generated, no form was touched, and no original data were modified.

| Review | Commit | Scope |
|---|---|---|
| Astra (GPT, ChatGPT Work) | `2be6905` | Code inspection, binary hash checks (reported), evidence search, knowledge base v1 |
| Claude Code (this session) | see [PROGRESS_CHECKPOINT.md](PROGRESS_CHECKPOINT.md) | Executed reproduction, independent recomputation, new mechanisms, code defects, final methodology, Codex specification |

## Start here

1. [recommended_final_methodology.md](recommended_final_methodology.md): the decision, including whether to do the 150 records and the readiness table.
2. [human_behavior_knowledge_base/consumer_perception_and_attention.md](human_behavior_knowledge_base/consumer_perception_and_attention.md): **what the B display actually changes (C1–C6)**. Read this before interpreting any result.
3. [codex_implementation_instructions.md](codex_implementation_instructions.md): the exact V2 specification and acceptance tests.

## All files

| File | Contents |
|---|---|
| [independent_scientific_audit.md](independent_scientific_audit.md) | Audit summary (Astra) plus second-review corrections |
| [overlooked_mechanisms_and_assumptions.md](overlooked_mechanisms_and_assumptions.md) | What earlier work missed |
| [simulator_methodology_review.md](simulator_methodology_review.md) | Code audit plus executed checks and new defects |
| [historical_data_and_expansion_review.md](historical_data_and_expansion_review.md) | The legacy 51 and the 51+99 question |
| [missing_value_strategy.md](missing_value_strategy.md) | Bounds and the concrete completion algorithm |
| [empirical_validation_requirements.md](empirical_validation_requirements.md) | Human-data status and LLM-simulation evidence |
| [recommended_final_methodology.md](recommended_final_methodology.md) | Consolidated decision (supersedes `final_approved_methodology.md`) |
| [codex_implementation_instructions.md](codex_implementation_instructions.md) | Part A specification; Part B Astra's criteria |
| [source_index.csv](source_index.csv) | 52 sources with verification level, context, applicability and limits |
| [remaining_unknowns.md](remaining_unknowns.md) | Ranked open questions |
| [PROGRESS_CHECKPOINT.md](PROGRESS_CHECKPOINT.md) | Resume point for any later model |
| `human_behavior_knowledge_base/` | Ten files: thinking, **perception and attention**, emotions, decisions, variability, survey response, contradictions, evidence→simulation mapping, unsupported claims, modeling requirements. Each Astra file has a second-review addendum. |

## Evidence conventions

- **Display fact:** from the archived instrument.
- **Human finding:** measured in a cited study.
- **Transfer hypothesis:** may apply; strength and frequency unknown.
- **Stipulation:** a number chosen for a simulation.

Verification levels per source are in `source_index.csv`. Psychological plausibility, software correctness and human-response accuracy are three different claims. Only the second is established here.
