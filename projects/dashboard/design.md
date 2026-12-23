# Dashboard design

Copy the CSS and markup from `design.html`; its variables hold the exact values.

**Colours:** cool grey background, green-black ink, light and dark. Marigold (`--need`) is only for things needing the user. Never use it for links, focus, errors or team status.

**Type:** Bahnschrift or DIN Alternate headings, system body text. Sizes 14, 16, 18, 20, 24, 28, 36, 44px. Nothing below 14px.

**Spacing:** mostly multiples of 4. Content 1120px wide. Layout changes at 1000px and 720px.

**Components:** top tabs, Needs you panel, dated list, project list with detail, six-stage bar, team rows. Lines separate sections; only Needs you is a filled panel.

**States**
- Needs you, empty: plain "Nothing needs you", no marigold, no count.
- Needs you, several: stack panels, newest first, each with its own reply.
- Working, up to one hour: filled dot, "Marked working at".
- Working, older: hollow dot, "Not confirmed since".
- No note: "No work recorded".
- Broken file: diamond, "Cannot read this status", plus the reason. Keep the project listed.
- Copy: "Copied", or select the text and explain the shortcut.

**Build changes:** remove "Design preview" and the examples box. Replace the line under the top bar with "Snapshot made at" and the time. Escape all file text.
