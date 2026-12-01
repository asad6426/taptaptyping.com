# TapTapTyping typing lessons: curriculum specification

## 1. Scope, assumptions and verification boundaries

**In scope:** typing lessons for English and Bangla only. The site's 20-language typing tests stay as they are. This package is content, rules and data; it does not change the website.

| Item | Status |
|---|---|
| English US QWERTY course, 83 lessons | Complete content. Drafted, needs human editing |
| Bangla phonetic track, output-focused | Complete content. **Not a key-by-key course.** No Latin keystroke sequences are given, because no input method mapping was verified |
| Bangla text-fluency track | Complete content, for learners who already use any Bangla input method |
| Bangla fixed-layout course (Bijoy, Probhat, Jatiya and others) | **Not built.** Only an extension schema and checklist, in `FIXED_LAYOUT_EXTENSION.md` |
| Native-speaker review of Bangla | **Not done.** Required before release |
| Learner testing | Not done. Durations and thresholds are estimates |

Assumptions:

- English lessons assume a US QWERTY physical keyboard. UK and other layouts move symbols such as `"`, `@` and `#`.
- Bangla text is Unicode, NFC-normalized, and uses `।` (U+0964) as the full stop.
- The site already has a grapheme-aware typing engine and server scoring (`typingtest/scoring.py`). The rules here are written to be compatible with it.

How to read the labels in this package:

| Label | Meaning |
|---|---|
| **Research-derived inspiration** | An idea taken from the products listed in section 2 |
| **Curriculum decision** | My choice for this course, open to change |
| **Configurable default** | A number in the data, such as 95% to pass, meant to be tuned |
| **Needs verification** | Native language, layout or engineering checks not yet done |

## 2. Research-to-design mapping

The research notes in the brief were used as supplied. **I did not browse the sources in this work**, so nothing below is a newly verified claim about those products, and none of their text was used.

| Idea (inspiration) | Where it appears here (curriculum decision) |
|---|---|
| New keys introduced in small groups, starting with F, J and Space, with review lessons | E1 and E2 add two keys at a time, with review lessons E1-05, E1-09, E2-03 and E2-07 |
| Progression into punctuation, words, sentences and practical text | E3 words, E4 sentence punctuation, E5 numbers, E6 real-world text |
| Visible progress, performance stars, tracking time, accuracy and WPM | Separate completed, passed and mastered states; dashboard in `DASHBOARD_ACCESSIBILITY_MEASUREMENT.md` |
| Per-key performance and adaptive, timing-aware practice | `ADAPTIVE_ENGINE.md`: per-skill accuracy and latency with confidence, and a 50/30/20 mix |
| Configurable language, layout and mode | Language, input method, layout and course are separate fields in every lesson |
| Short exercises, optional rewards and group features | Lessons of about 3 to 5 minutes; rewards and social features optional and last in priority |
| Simple progression with tests | Module checkpoints and a final assessment per course |

## 3. Course structure

Exact lesson lists are in `COURSE_MAPS.md`, generated from the data.

### English (EN-QWERTY): 83 lessons

| Module | Lessons | Focus |
|---|---|---|
| E0 Orientation and placement | 3 | Posture, home position, placement, path choice |
| E1 Keyboard foundation | 12 | Home row, then E, I, R, U, G, H, T, Y, W, O |
| E2 Full alphabet | 16 | Remaining letters, hand coordination, Shift, full stop and comma |
| E3 Word fluency | 12 | Common words, letter pairs, endings, rhythm |
| E4 Sentence accuracy | 12 | Capitals and each punctuation mark in turn |
| E5 Numbers and symbols | 8 | Number row, dates, times, money, addresses, brackets |
| E6 Real-world typing | 12 | Messages, email, lists, forms, data entry, proofreading; E6-11 optional code-style text |
| E7 Speed and consistency | 8 | Rhythm, 1, 2 and 3-minute practice, mock work check, final assessment |

The module sizes are product targets from the brief, not validated numbers.

### Bangla: 70 unique lessons

| Group | Lessons | Path |
|---|---|---|
| Shared (BN-S01 to BN-S08) | 8 | Orientation, setup, placement, punctuation, both digit systems, final assessment. Used by both tracks, counted once |
| Phonetic track, output-focused (BP-) | 36 | Letters in 11 groups and a review, vowel-sign order and pairs, 8 conjunct lessons, topic words, sentences, paragraphs, 3 checkpoints |
| Text-fluency track (BF-) | 26 | Word bands, conjunct-heavy words, sentences, paragraphs, 6 real-world formats, accuracy and look-alike characters, timed practice, 2 checkpoints |

**Curriculum decisions for Bangla:**

- **Not translated from English.** The phonetic track follows what Bangla writing needs: letters, then vowel signs, then conjuncts by type (র-ফলা, য-ফলা, রেফ, ব-ফলা and ম-ফলা, nasal, স and ষ, special shapes), then words, punctuation, sentences and paragraphs.
- **Restricted content.** Until a letter or conjunct is taught, no text uses it. `tools/validate.py` checks this on the phonetic track, and found and fixed two slips during this work.
- **No keystrokes.** Lessons name only the output, and tell learners to use their own input method's guide.
- **Separate digit practice.** Bangla digits (BN-S06) and English digits (BN-S07) are practised separately.

### Lesson structure

Most standard lessons have five exercises:

1. **Guided:** the new skill, with hints.
2. **Mixed:** new and old material together.
3. **Application:** words, sentences or practical text.
4. **Mini-check:** new material, scored.
5. **Review:** optional and short.

Exceptions: orientation, setup, placement, timed and final lessons have their own exercise sets.

## 4. Learner paths

| Path | Route |
|---|---|
| Absolute beginner | E0, then everything in order. Bangla: BN-S01 to BN-S03, then the phonetic track |
| Existing typist | Placement (E0-02 or BN-S03) chooses the start. Module checkpoints allow testing out. See `data/paths.json` |
| Job or work preparation | Placement, then E6 and E7, or the BF-R, BF-A and BF-T lessons. Generic practice, not an official exam |
| Returning learner | Resume point plus a short review sized to the time away. See `ADAPTIVE_ENGINE.md` |

## 5. Language and input architecture

Every lesson keeps these separate:

| Field | Values |
|---|---|
| `language` | `en` or `bn`, the practice text |
| `interface_language` | `en`, with Bangla translations of instructions, or `bn`, with English translations |
| `input_method` | `direct_keyboard`, `bangla_phonetic_unspecified` or `learner_selected` |
| `keyboard_layout` | `us_qwerty` for English; `null` for Bangla, because no layout is assumed |
| `course_id` | `EN-QWERTY`, `BN-SHARED`, `BN-PHONETIC` or `BN-FLUENCY` |
| `level` | `beginner`, `beginner_plus`, `intermediate`, `advanced` or `any` |

Desktop touch-typing lessons (all of E0 to E7) are marked for physical keyboards. Phone keyboards can use the Bangla fluency track and text banks for text practice, but they do not teach finger technique, and their speed goals must not be shared with desktop results.

## 6. Other documents

| Document | Contents |
|---|---|
| `README.md` | Data structure, build steps, release checklist |
| `SCHEMA.md`, `schema/lesson.schema.json` | Data schema |
| `COURSE_MAPS.md` | Every lesson in order |
| `ASSESSMENT_AND_SCORING.md` | Pass, mastery, placement, scoring and input rules |
| `ADAPTIVE_ENGINE.md` | Adaptive practice with worked examples |
| `DAILY_PLAN.md`, `data/ui_copy.json` | Today's Plan and bilingual interface text |
| `DASHBOARD_ACCESSIBILITY_MEASUREMENT.md` | Dashboard, accessibility and measurement |
| `FIXED_LAYOUT_EXTENSION.md` | How to add a verified Bangla fixed-layout course later |
| `QA_REPORT.md`, `MANIFEST.md` | Check results and completion manifest |
