# Lab Resources — Oxford Planetary Health Informatics Lab

Living documents the whole lab uses. These aren't code — they're operational files that change frequently and are maintained collaboratively.

## Contents

| File | Purpose |
|------|---------|
| [`PHI Conference Tracker.xlsx`](PHI%20Conference%20Tracker.xlsx) | Living spreadsheet tracking conference deadlines (CFPs, abstract / paper deadlines, notification dates, venues) relevant to the lab. **Update in place** as new conferences come in or deadlines change. |

> When you add a new lab-wide document, list it in this table so it's discoverable.

---

## Workflow — editing the conference tracker

```bash
# 1. Always pull immediately before editing
git pull

# 2. Open the spreadsheet
#    On Windows: double-click in Explorer, or open in Excel / LibreOffice
#    Online: open via GitHub UI, then "Open in Excel for the web"

# 3. Save your edits, then commit and push
git add "PHI Conference Tracker.xlsx"
git commit -m "Update conference tracker: <what changed>"
git push
```

### ⚠️ Conflict-avoidance note

`.xlsx` files are binary, so git can't merge concurrent edits cleanly — if two people edit at the same time, the second push will be rejected and the second person has to pick a winner manually.

**To minimise conflicts:**
- **Pull immediately before editing** (don't keep the file open with stale state).
- **Coordinate large edits** via the lab chat / Slack when possible.
- **Push promptly** after small edits — don't sit on changes for hours.
- For very high-frequency editing, consider mirroring this in a Google Sheet and treating the xlsx as a periodic snapshot.

---

## Adding a new lab resource

1. Drop the file into this folder.
2. Add it to the **Contents** table above with a one-line purpose.
3. Commit and push.

Examples of things that belong here:
- Onboarding guides
- Internal templates (figure templates, slide decks, paper boilerplate)
- Deadline / milestone trackers
- Reading lists
- Lab calendars exported to a structured format

If a document is private to one project, put it in that project's folder instead — `lab_resources/` is for things used by **most or all** of the lab.

---

## Contact

- **Lab:** [Planetary Health Informatics Lab](https://www.ndorms.ox.ac.uk/research/research-groups/planetary-health-informatics-1), NDORMS, University of Oxford
- **Email:** orms1036@ox.ac.uk
