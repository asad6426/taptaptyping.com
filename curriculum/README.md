# TapTapTyping typing lessons package

The full English and Bangla typing-lesson curriculum for TapTapTyping: lesson content, exercises, rules and specifications. It does not change the website; the site's 20-language typing tests stay as they are.

## What is here

| Path | Contents |
|---|---|
| `CURRICULUM.md` | Scope, verification boundaries, research mapping, course structure, learner paths |
| `COURSE_MAPS.md` | Every lesson in order. Generated |
| `SCHEMA.md`, `schema/lesson.schema.json` | Data schema |
| `data/english/` | 83 English lessons in 8 module files |
| `data/bangla/` | 70 Bangla lessons: shared, phonetic track, fluency track |
| `data/banks/` | Practice banks, with assessment passages kept separate |
| `data/paths.json`, `data/ui_copy.json` | Placement and path rules; bilingual interface copy |
| `ASSESSMENT_AND_SCORING.md` | Pass and mastery rules, scoring and input rules, Bangla edge cases |
| `ADAPTIVE_ENGINE.md` | Adaptive practice with pseudocode and worked examples |
| `DAILY_PLAN.md` | Today's Plan and return experience |
| `DASHBOARD_ACCESSIBILITY_MEASUREMENT.md` | Dashboard, accessibility, metrics, experiment |
| `FIXED_LAYOUT_EXTENSION.md` | How to add a verified Bangla fixed-layout course later |
| `QA_REPORT.md`, `MANIFEST.md` | Check results and completion manifest. Generated |
| `tools/` | Content sources, build, validator and document generator |

## Building

Edit text in `tools/content_*.py`, never in `data/`, then run:

```
cd curriculum/tools
python build.py
python validate.py
python render_docs.py
```

`validate.py` exits with an error if any check fails. It also needs `typingtest/scoring.py` from the site, which it uses to count text units the same way the site does. `jsonschema` is optional; without it the schema check reports as skipped.

## Implementation boundaries

- This is content and specification, not an application. It does not include lesson pages, the dashboard or the adaptive engine.
- The site's existing engine (`static/typingtest/engine.js`, `typingtest/scoring.py`) already follows the unit, IME and timer rules here. Lesson pages, progress storage and the adaptive engine still need building.
- The Bangla phonetic track teaches output only. It contains no keystroke sequences.
- There is no fixed-layout Bangla course.

## Release checklist

**Content**

- [ ] A native Bangla editor reviews all Bangla lessons, banks and interface copy, then sets `editorial_status` to `approved`.
- [ ] An English editor reviews the English lessons and banks.
- [ ] A reviewer confirms that the BF-A01 কি/কী guidance follows the chosen spelling standard.

**Input and layout**

- [ ] Check the Bangla edge cases in `ASSESSMENT_AND_SCORING.md`: ZWJ and ZWNJ, khanda ta, and any accepted variants.
- [ ] Test the phonetic track with at least two common phonetic input methods, confirming each conjunct can be produced.
- [ ] Test English lessons on a UK keyboard, or limit them to US QWERTY.

**Engineering**

- [ ] Build lesson pages and progress storage. Store the scoring version `L1` with every result.
- [ ] Keep assessment passages out of practice selection.
- [ ] Add the accessibility settings and an untimed mode.

**Product**

- [ ] Tune the placement and flagging thresholds with real data.
- [ ] Measure lesson durations with learners and update the estimates.
- [ ] Run the experiment in `DASHBOARD_ACCESSIBILITY_MEASUREMENT.md` with outcomes defined in advance.
