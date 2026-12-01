# Dashboard, accessibility and measurement

## Dashboard

The dashboard answers four questions, in this order.

| Question | Panel | Rule |
|---|---|---|
| What should I do now? | One primary button: Continue or Today's Plan | Always visible at the top |
| What improved? | Accuracy trend and comparable speed trend | Only results with the same language, input method, duration or length, text type and correction policy are plotted together. Each line is labelled with those settings |
| What needs practice? | Up to 3 weakest skills with medium or high confidence | Low-confidence skills are hidden until there is enough data |
| What comes next? | The next milestone: checkpoint, module or final | Shows completed, passed and mastered as separate counts |

### Other panels

| Panel | What it shows |
|---|---|
| Active practice time | Minutes per day and week, excluding idle time |
| Weekly activity | Practice days this week, with no streak penalty |
| Completion versus mastery | For example, 24 lessons completed, 20 passed, 11 mastered |

**Leaderboards and social features are optional and never on the beginner dashboard.** A beginner sees only their own progress.

## Accessibility

| Need | Rule |
|---|---|
| Keyboard navigation | Every control reachable with Tab, in a logical order, with a visible focus outline |
| Text size | At least three sizes for practice text |
| High contrast | An option that meets WCAG AA for all states |
| Reduced motion | Follows the system setting, with a manual switch |
| Errors not shown by colour alone | Wrong units are underlined and shaded, not only red |
| Sound | Off by default, optional |
| Screen readers | Instructions are read once. Results are announced as one summary (`results_screen_reader_summary` in `ui_copy.json`). Characters are **not** announced as they are typed |
| Untimed learning | Any lesson can run untimed, with no speed goals |
| Breaks | An optional reminder after 20 minutes of active practice. It makes no health claims |

### Device context

Desktop lessons teach physical-keyboard technique. Phones and tablets get text practice through the fluency track, the banks and timed tests, with:

- **Separate goals:** speed goals are separate from desktop goals.
- **Separate results:** results are stored with `device_class = touch` and never mixed with desktop results.
- **Honest wording:** no claim that thumb typing builds touch-typing technique.

## Measurement

### Definitions

- **Practice session:** at least one exercise completed, or at least 60 seconds of active typing. Opening the site or a lesson page does not count.
- **Return practice on day N:** a practice session on calendar day N after the first practice session, in the learner's time zone.

| Metric | Numerator | Denominator |
|---|---|---|
| First-session lesson completion | New learners who complete their first lesson in their first session | New learners who start a lesson |
| D1 return practice | Learners with a practice session on day 1 | Learners whose first practice session was 1 or more days ago |
| D7 return practice | Learners with a practice session on any of days 1 to 7 | Learners whose first practice session was 7 or more days ago |
| Weekly active practice days | Mean number of distinct days with a practice session | Learners with at least one session that week |
| Lesson completion rate | Completions of lesson X | Starts of lesson X |
| Comparable skill improvement | Change in median net WPM and accuracy | Learners with 3 or more results at the same settings in both week 1 and week 4 |
| Drop-off | Learners who leave at each lesson and screen | Learners who reached that lesson and screen |

**Analytics privacy:** events carry lesson ID, exercise type, accuracy, net WPM, duration and settings, never the typed text.

### Initial experiment

| Group | Experience |
|---|---|
| A | The normal lesson list |
| B | A personalised Today's Plan on the home screen, with the lesson list one tap away |

- **Assignment:** randomise by new learner, 50/50, for 4 weeks.
- **Primary outcomes:** comparable skill improvement and D7 return practice.
- **Guardrails:**
  - First-session completion.
  - Accuracy on unseen text, so that extra practice does not come from easier content.
- **What is decided in advance:** the sample size and the minimum effect worth acting on, before the experiment starts. No uplift is assumed.

## Implementation priorities

1. **The core curriculum:** this package after native review.
2. **Resume and a clear next action.**
3. **Useful feedback:** one achievement and one next step per result.
4. **Adaptive review.**
5. **Today's Plan and the progress dashboard.**
6. **Optional rewards and social features.**
