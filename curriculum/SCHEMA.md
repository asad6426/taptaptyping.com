# Data schema

The formal schema is in `schema/lesson.schema.json` (JSON Schema 2020-12). `tools/validate.py` checks every lesson against it.

## Files

| File | Shape |
|---|---|
| `data/english/E0.json` to `E7.json` | `{course_id, module_id, lessons: [Lesson]}` |
| `data/bangla/BN-SHARED.json`, `BN-PHONETIC.json`, `BN-FLUENCY.json` | `{course_id, lessons: [Lesson]}` |
| `data/banks/practice_banks.json` | `{english \| bangla: {sentence_sets, paragraphs, punctuation_numbers: [BankItem]}}` |
| `data/banks/assessment_passages.json` | `{english \| bangla: [BankItem]}`. Never used as practice |
| `data/course_maps.json` | Lesson order for each track |
| `data/paths.json` | Placement, test-out and path rules |
| `data/ui_copy.json` | Bilingual interface strings |

## Lesson fields

| Field | Notes |
|---|---|
| `id` | Unique. `E1-04`, `BN-S03`, `BP-C02`, `BF-R05` and so on |
| `version` | Content version, `1.0.0` |
| `course_id`, `module_id` | Course and module |
| `language`, `interface_language` | Practice-text language and instruction language |
| `input_method`, `keyboard_layout` | Kept separate. `keyboard_layout` is `null` for Bangla, because no layout is assumed |
| `title`, `title_translation` | The title in the interface language and its translation |
| `level`, `kind`, `optional` | `kind` marks standard, review, checkpoint, timed, placement, setup, orientation or final lessons |
| `objectives` | Learner-facing goals |
| `prerequisites` | All must be passed |
| `prerequisites_any` | One is enough; used where the Bangla tracks join |
| `estimated_duration_seconds` | Editorial estimate, not measured |
| `new_skills`, `review_skills` | Skill IDs, such as `key:e` or `output:ক্ষ` |
| `allowed_characters` | Restricted English lessons list them. Bangla letter lessons say `checked_by_validator`. `null` means unrestricted |
| `restriction_note` | Any declared exception |
| `instructions` | `{en, bn}` |
| `exercises` | See below |
| `assessment` | For checkpoints, placement and final lessons |
| `pass_rules`, `mastery_rules` | Configurable thresholds. `mastery_rules` is `null` where mastery does not apply |
| `remediation` | What happens after a fail |
| `next_lesson_ids`, `next_by_track`, `optional_next_ids` | What comes next; at least one is set unless the lesson is a final |
| `tags` | Free tags |
| `editorial_status` | `drafted_unreviewed` for everything in this version |
| `mapping_validation_status` | `not_applicable_standard_qwerty` for English, `output_focused_no_keystroke_claims` for Bangla |

## Exercise fields

| Field | Notes |
|---|---|
| `id` | `<lesson id>-X<n>` |
| `type` | guided, mixed, application, mini_check, review, timed, assessment or setup |
| `text` | NFC-normalized text, or `null` when `bank_ref` is set |
| `bank_ref` | Assessment passage ID. Resolved at runtime and checked by the validator |
| `skill_targets` | What the exercise trains |
| `hint_policy` | `keyboard_guide_and_finger_hints`, `finger_hint_after_error`, `hint_on_request` or `no_hints` |
| `correction_policy` | `learning` (Backspace free), `learning_counted` (corrections counted in accuracy) or `assessment_strict` |
| `completion` | `{type: complete_text}` or `{type: timed, seconds}` |
| `eligibility` | Device classes |
| `measured` | Code points, text units (the site's grapheme splitter) and space-separated words |

## Bank item fields

`id`, `language`, `difficulty`, `purpose`, `text`, `skill_tags`, `suitable_for`, `prerequisites`, `measured` and `editorial_status`.
