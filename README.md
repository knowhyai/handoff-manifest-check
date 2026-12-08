# handoff-manifest-check

> **Live browser demo & full guide (zero upload):** [https://skill.knowhy.net/skills/delivery-receipt-desk/](https://skill.knowhy.net/skills/delivery-receipt-desk/) · [All 12 Offline Skills](https://skill.knowhy.net/)

Make and recheck a SHA-256 inventory for one directory. Requires Python 3.9+ and runs locally with the standard library.

```sh
python3 handoff_check.py make example > example-manifest.json
python3 handoff_check.py check example example-manifest.json
python3 selftest.py
```

Keep the generated JSON outside the scanned directory. Exit codes are 0 for success, 1 for differences and 2 for unreadable input. The included text files are fictional.

Delivery Receipt Desk adds ZIP and manifest comparison and shareable delivery review workflows. [Try the demo on itch.io](https://knowhy.itch.io/delivery-receipt-desk) · [Get the full desk on Gumroad](https://orientai.gumroad.com/l/delivery-receipt-desk) · [Visit the Ko-fi shop](https://ko-fi.com/knowhy/shop)

Released under the MIT License.
