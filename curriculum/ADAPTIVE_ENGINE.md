# Adaptive practice specification

Transparent rules, no machine learning. All numbers are **testable initial configuration**.

## 1. What is tracked

| Signal | English | Bangla |
|---|---|---|
| Unit accuracy | Per key, such as `e` or `;` | Per output unit, such as `ি` combined with its consonant, or `ক্ষ` |
| Latency | Time from the previous committed key to this key | Only when the input method gives per-unit commits. Otherwise not used |
| Transitions | Key pairs, such as `ed` or `ol` | Unit pairs, such as `র্ম` after a vowel sign |
| Repeated corrections | Units deleted and retyped | Same |
| Difficult words | Words with at least one error | Same |
| Unseen-text performance | Accuracy on text typed for the first time | Same |
| Retention | Accuracy on a skill after 7 or more days without practising it | Same |

**Physical-key skill is never inferred from final Bangla text.** A wrong `ক্ষ` might come from the input method's rules rather than a finger error, so the Bangla engine works on output units and conjunct types only.

## 2. Evidence rules

- **Minimum sample:**
  - A skill needs at least 20 attempts before it can be labelled weak or strong.
  - Below that, its confidence is `low` and it is only eligible for review mixing.
- **Smoothing:** accuracy is an exponentially weighted average with α = 0.2, so one mistake cannot make a skill weak.
- **Speed is separate from accuracy:**
  - A skill is `slow` if its median latency is above 1.5 × the learner's median for that level.
  - It is `inaccurate` if its smoothed accuracy is below 0.92.
  - A skill can be both.
- **Idle time:** gaps over 2 seconds are dropped from latency.
- **Composition time** is never counted as latency.
- **Accessibility:** when untimed mode is on, latency is not used to label skills.

## 3. Data schemas

```json
{
  "learner": {
    "learner_id": "string",
    "language": "en | bn",
    "course_id": "EN-QWERTY | BN-PHONETIC | BN-FLUENCY",
    "input_method": "string",
    "keyboard_layout": "string | null",
    "device_class": "desktop_physical_keyboard | touch",
    "accessibility": {"untimed": false, "no_speed_goals": false},
    "current_lesson_id": "string",
    "lesson_states": {"E1-04": "passed"},
    "last_practice_at": "ISO 8601",
    "daily_minutes_target": 5
  },
  "skill": {
    "skill_id": "key:e | unit:ক্ষ | conjunct:ra_phala | transition:ed | word:because",
    "attempts": 0,
    "smoothed_accuracy": null,
    "median_latency_ms": null,
    "confidence": "low | medium | high",
    "status": "new | learning | weak_accuracy | weak_speed | solid | mastered",
    "last_practiced_at": null,
    "next_review_at": null,
    "review_interval_days": 1
  }
}
```

**Confidence:** `low` below 20 attempts, `medium` from 20 to 79, `high` from 80.

## 4. Content mix and selection

The default session mix is **50% weak skills, 30% review and 20% new challenge**, by time.

**Content eligibility:**

- Practice texts must use only characters and conjuncts the learner has been taught; the course order defines what that is.
- Assessment passages are never used.
- Texts the learner saw in the last 3 days are avoided where an alternative exists.

**Cold start:** with no skill data, follow the lesson sequence. The adaptive mix starts after 3 completed lessons or 200 typed units.

```text
function build_session(learner, minutes):
    budget = minutes * 60
    eligible = texts_using_only(learner.taught_units) minus assessment_passages
    weak    = skills where status in (weak_accuracy, weak_speed) and confidence != low
    review  = skills where next_review_at <= now
    new     = next lesson from the sequence, or next unit to learn

    if learner has fewer than 3 completed lessons:
        return [next lesson in sequence]                       # cold start

    plan = []
    plan += pick_texts(eligible, rich_in=weak,   seconds=0.5 * budget)
    plan += pick_texts(eligible, rich_in=review, seconds=0.3 * budget)
    plan += [new activity for 0.2 * budget]
    if weak is empty:   give its share to review, then to new
    if review is empty: give its share to new
    return plan

function pick_texts(eligible, rich_in, seconds):
    score each text = count of target units in text / text length
    prefer unseen texts, then the oldest seen
    take texts until seconds are filled (estimate = units / learner CPM)

function after_exercise(results):
    for each unit attempt:
        skill.attempts += 1
        skill.smoothed_accuracy = 0.8 * old + 0.2 * (1 if correct else 0)
        if latency is valid: update the median of the last 50 latencies
    update status from the thresholds in section 2
    schedule review (section 5)
```

## 5. Review scheduling

A skill that is `solid` or `mastered` is scheduled for review at intervals of 1, 3, 7, 14 and then 30 days.

- **Pass on review** (accuracy ≥ 0.95): the interval moves up one step.
- **Fail:** the interval drops back to 1 day and the status returns to `learning`.

### Return after time away

| Time away | Plan |
|---|---|
| Under 2 days | Resume, with a 30-second warm-up |
| 2 to 7 days | 90 seconds of review on the last module's weakest skills, then resume |
| 8 to 30 days | Retake the last checkpoint's mini-check. Below 95%, review that module first |
| Over 30 days | Offer a short placement check. Progress is kept; only the starting point is suggested |

## 6. Difficulty and exit criteria

**Difficulty:**

- **Step down:** two exercises in a row below 90% accuracy move to shorter text of the same skill.
- **Step up:** two exercises in a row at 98% or better move to longer or mixed text.

**Exit criteria:** a weak skill leaves the weak list after 40 attempts at a smoothed accuracy of 0.96 or better, spread over at least 2 sessions.

## 7. Worked examples

These are illustrations, not real learner data.

### English learner

**Rafi** has finished E2-07.

**Skill data:**

| Skill | Attempts | Accuracy | Median latency | Status |
|---|---|---|---|---|
| `key:b` | 64 | 0.86 | 410 ms | weak accuracy |
| `transition:ve` | 22 | 0.95 | 690 ms (learner median 300 ms) | weak speed |
| `key:z` | 9 | 0.78 | — | low confidence, not labelled |
| `key:e` | — | — | — | due for review today |

**His 5-minute session:**

1. **2.5 minutes, weak:** E2-05 review text, plus bank text rich in `b` and `ve`, all using letters only.
2. **1.5 minutes, review:** text heavy in `e` from E1-07.
3. **1 minute, new:** E2-08 left-hand words, which also brings more `z` and `b` attempts.

After the session, `key:b` rises to 0.90, still weak. `key:z` reaches 21 attempts and can now be labelled.

### Bangla learner

**Mitu** is on the phonetic track and has finished BP-C04.

**Skill data:**

| Skill | Attempts | Accuracy | Status |
|---|---|---|---|
| `conjunct:reph` (রেফ) | 48 | 0.84 | weak accuracy; she often types the reph on the wrong consonant |
| `unit:ি` versus `unit:ী` | 120 | 0.91 | weak accuracy |
| Latency | — | — | not used: her input method commits whole words, so per-unit timing is unreliable |

**Her 5-minute session:**

1. **2.5 minutes, weak:** BP-C03 review and mini-check text with রেফ words, plus BP-V02 short and long vowel pairs.
2. **1.5 minutes, review:** র-ফলা words from BP-C01, due today.
3. **1 minute, new:** the start of BP-C05.

All text uses only conjuncts taught up to BP-C04, plus the first nasal conjuncts introduced in BP-C05.
