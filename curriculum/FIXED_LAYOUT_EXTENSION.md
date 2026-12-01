# Bangla fixed-layout courses: extension schema and validation checklist

**No fixed-layout Bangla course exists in this package.** Bijoy, Probhat, Jatiya (National) and other layouts each map keys differently, and none of their mappings was verified here. Writing them from memory would risk teaching the wrong keys, so they were deliberately left out.

## Layout mapping file

A new layout needs one mapping file, with a source for every entry.

```json
{
  "layout_id": "bn_example_layout",
  "name": "Layout name as published",
  "version": "exact version or edition",
  "source": {"type": "official_spec | vendor_documentation | measured_on_device", "reference": "URL or document", "checked_on": "YYYY-MM-DD"},
  "licence_notes": "Is the layout free to teach? Any trademark limits?",
  "unicode_output": true,
  "platforms_tested": ["Windows 11 + vendor driver x.y", "Android keyboard x.y"],
  "keys": [
    {
      "physical_key": "KeyJ",
      "shift": false,
      "altgr": false,
      "output": "ক",
      "output_name": "BENGALI LETTER KA",
      "is_dead_or_prefix": false,
      "verified_by": "reviewer id",
      "verified_on": "YYYY-MM-DD"
    }
  ],
  "sequences": [
    {"keys": ["KeyJ", "KeyG", "KeyH"], "output": "ক্ষ", "note": "how this layout builds ক্ষ", "verified_by": "reviewer id"}
  ]
}
```

`physical_key` uses W3C `KeyboardEvent.code` values, so the mapping is independent of the operating system's language setting.

## Building a course from it

- **Reuse the content:** keep the BP- lesson content and add a parallel course with `course_id: BN-LAYOUT-<layout_id>`.
- **Order by keys:** reorder the letter groups by home-row position for that layout. Bangla letter frequency is the tiebreak.
- **Set each lesson's fields:**
  - `keyboard_layout` is the `layout_id`.
  - `input_method` is `fixed_layout`.
  - `mapping_validation_status` is `verified` only after the checklist below is complete.
- **Generate finger hints** from `keys` only, never by hand.
- **Track key-level skills:** they become possible because physical keys are known, so the adaptive engine can use `key:<code>` skills for this course only.

## Validation checklist

- [ ] Mapping comes from an authoritative or measured source, with a reference recorded.
- [ ] Licence and trademark position checked for teaching the layout.
- [ ] Every key and Shift state typed on each listed platform. The output matches `output` exactly, as Unicode code points.
- [ ] Every conjunct used in the BP- content has a verified sequence in `sequences`.
- [ ] Output is Unicode, not a legacy font encoding. No non-Unicode font is required.
- [ ] ZWJ and ZWNJ behaviour documented for this layout.
- [ ] A native speaker reviewed the reordered letter groups.
- [ ] A validator check confirms that every lesson's finger hints come from the mapping file.
- [ ] Two independent reviewers signed off.
