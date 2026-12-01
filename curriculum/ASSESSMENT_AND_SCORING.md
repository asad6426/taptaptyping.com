# Assessment and scoring specification

All numbers here are **configurable defaults**, not research-validated standards.

## 1. Three separate states

| State | Meaning | How it is reached |
|---|---|---|
| Completed | Every required exercise was finished | Typing each exercise to the end, or the timer ending |
| Passed | Good enough to move on | The lesson's `pass_rules`: by default, 95% accuracy on the mini-check |
| Mastered | Reliable on unseen text | 98% accuracy on **two different** texts, at least one never seen before, each of 40 or more text units |

A lesson can be completed without being passed. Mastery is never granted from one passage typed repeatedly: a text the learner has already completed counts as `seen`, and at least one of the two mastery results must come from unseen text.

### Beginner and short-exercise exceptions

| Lesson | Pass rule | Reason |
|---|---|---|
| E1 lessons and Bangla letter lessons (BP-F, BN-S0x) | 90% | Their mini-checks are short, so one slip in 20 units already costs 5% |
| Orientation, setup, placement | No pass state | Participation only |
| Mastery on exercises under 40 units | Combine consecutive exercises until they reach 40 units | Otherwise one error decides mastery |

**There is no WPM gate before E7.** In E7, speed goals are personal: beat your own median for that duration, at 95% accuracy or better. Accessibility settings can turn off timed exercises and speed goals entirely.

## 2. Placement, checkpoints, final, retest and remediation

**Placement:** E0-02 and BN-S03 use the separate assessment passages. The mapping from results to starting points is in `data/paths.json`. A learner can always choose an earlier start.

**Module checkpoints:** E1-12, E2-16, E3-12, E4-12, E5-08, E6-12, BP-K01 to BP-K03, BF-K01 and BF-K02. They are passed on the application and mini-check exercises, both of which are unseen if the learner arrived through the normal path.

**Testing out:** a learner may take a checkpoint before its module. Reaching mastery marks the module `skipped_by_test`, which is neither completed nor mastered, so the dashboard stays honest.

**Final assessment:** E7-08 and BN-S08 run in assessment mode on passages that never appear in practice. The course is passed at 95% accuracy. Speed is reported but never gates the result.

**Retest:**

- Up to 2 attempts per checkpoint or final per day.
- A failed final unlocks targeted review first, and a retest after 24 hours.
- Retests use the other assessment passage, or new generated text where the lesson allows it.

**Remediation:** every lesson names a review exercise and a fallback lesson. The order is:

1. Show the learner's weakest characters.
2. Run the 1 to 2-minute review exercise.
3. Retry with new text.
4. If the learner fails twice, suggest the fallback lesson.

**Return after inactivity:** see `ADAPTIVE_ENGINE.md`. Mastered skills are rechecked, not reset.

**No eyes-free claim.** A browser cannot tell whether a learner is looking at the keyboard. The course encourages it in instructions but never claims to verify it.

## 3. Scoring rules

Scoring version `L1`. Store it with every result, and change it whenever a rule changes.

### Text unit

| Language | Unit |
|---|---|
| English | One character. Spaces, punctuation and line breaks each count as one |
| Bangla | One grapheme cluster after NFC normalization: a base letter with its vowel signs and marks. Indic conjuncts joined by hasanta form one unit (the site's `typingtest/scoring.py`) |

**Bangla units are not keystrokes.** One unit like `ক্ষ` may take several keystrokes in one input method and fewer in another, so the course never reports or compares keystrokes for Bangla.

### Timer and time

- **Start:** the timer starts at the first committed character. Focusing the field or an uncommitted IME composition does not start it.
- **Learning mode (untimed exercises):** active time excludes gaps longer than 5 seconds and time while the tab is hidden. Active time is what the dashboard reports.
- **Timed exercises and assessments:** the timer never pauses. It runs from a monotonic clock, so switching tabs neither stops nor extends it.
- **Elapsed time** runs from the first committed unit to the end. A timed exercise always uses its full duration.

### What is compared

- **Submitted text:** the final committed text, compared unit by unit with the target, by position.
- **Normalization:** both the target and the input are converted to NFC. Nothing else is changed: accents, vowel signs and punctuation are never removed or folded.

### Errors and corrections

| Term | Definition |
|---|---|
| Attempt | Each time a unit position is settled, meaning the learner moved past it. Retyping a position after deleting it is a new attempt |
| Corrected error | A position that was wrong when settled and is right in the final text |
| Uncorrected error | A position that is wrong in the final text |
| Extra characters | Units beyond the end of the target count as uncorrected errors, one each |
| Missing characters | In complete-text mode the exercise cannot finish until every unit is typed. In timed mode untyped units are ignored |
| Unfinished unit | A last unit that can still become the target unit, such as `e` on the way to `é`, or `ক` on the way to `ক্ষ`, is not scored yet |
| Backspace | Never an error in itself. Each deleted unit adds one to `corrections` |

**Accuracy** is correct attempts divided by all attempts. A corrected error therefore lowers accuracy once, when it was first settled wrong, and is not counted again.

### Speed

| Measure | Formula |
|---|---|
| Gross WPM | All typed units ÷ 5 ÷ minutes |
| Net WPM | Correct units in the final text ÷ 5 ÷ minutes |
| CPM | Correct units ÷ minutes |

**No double penalty.** Net WPM only counts correct final units, and nothing else is subtracted for errors. The dashboard shows net WPM and accuracy; gross WPM is kept for analysis.

**Bangla speed** is shown as CPM, in text units, first. "WPM (5-unit)" is shown second and labelled, because it does not count Bangla words. English and Bangla speeds are never shown as equivalent, and Bangla speeds are only compared within the same input method.

### Paste, repetition and score types

- **Paste:** blocked in all exercises except the custom text box. In an assessment a paste attempt marks the result `practice_only`.
- **Repeated content:**
  - Every result stores `text_seen_before`.
  - Repeated texts count for completion and passing, but not as the unseen half of mastery.
  - Personal bests only compare results of the same text type, length and settings.
- **Lesson score versus test score:**
  - A lesson score is accuracy on its mini-check, with net WPM reported.
  - A test or assessment score is accuracy and net WPM on the whole passage, in assessment mode, against the assessment rules.

## 4. Input and IME rules

- **Composition events:**
  - Text between `compositionstart` and `compositionend` is pending. It is shown but not scored, and never marked as an error.
  - It is committed at `compositionend`. Enter that confirms a composition does not end an exercise.
  - If the time runs out during a composition, the pending text is discarded.
- **Line breaks:** Enter is only accepted as text where the target has a line break.
- **Learning mode** allows Backspace freely and gives hints. **Assessment mode** allows Backspace but counts every correction, gives no hints, and blocks paste.

### Bangla edge cases and their handling

| Case | Handling | Status |
|---|---|---|
| `য়`, `ড়`, `ঢ়` typed precomposed or as letter plus nukta | NFC makes both the same | Handled |
| Zero-width joiner or non-joiner (ZWJ or ZWNJ) in the input, inserted by some input methods to control conjunct shape | Removed from the input before comparison and logged. The target never contains them | **Needs review:** confirm no lesson needs a visible non-conjunct form |
| `ৎ` (khanda ta) versus `ত` + `্` + ZWJ | Not treated as equal. The target uses `ৎ` | **Needs review**, with a possible per-item `accepted_variants` list |
| Different rendering of the same conjunct by fonts | Comparison is on Unicode, never on appearance | Handled |
| `কি` and `কী` | Different words with different meanings; never folded | Handled. BF-A01 teaches the difference |
| Bangla `।` versus a typed `.` | Different characters. A `.` where `।` is expected is an error | Curriculum decision; the instruction tells learners |

No target text is ever changed to make matching easier. Accepted alternatives must be listed explicitly per exercise, and each one needs native review.

## 5. Suspicious results

- **What gets flagged:** results that are much faster than the learner's history (above their personal median plus 3 median absolute deviations), or that show uniform inter-key timing, are flagged for review rather than rejected.
- **What it means:** a flag never means cheating. It only means "not counted publicly until checked".
- **What is not done:** no camera, screen capture or keystroke logging beyond the timing statistics needed for adaptive practice.
