# Design notes

Second design, based on two pictures the user sent: soft rounded pastel cards with an icon rail, and a board of connected steps. `design.html` is the reference. It replaces the first design.

- **Build:** keep the markup, styles and drawing code. Fill the `DATA` object from the `STATUS.md` files and `docs/teams.md`, and set `preview` to false. Read `Files` from the project folder.
- **Colours:** sage, pink, yellow, lavender and sky for cards. Black marks where you are. Red is only for "Needs you".
- **Type:** Outfit (SIL Open Font License), embedded in the page. Nothing under 14px.
- **Shape:** 26 to 40px corners, no borders or shadows.
- **People:** initials in circles, not photos, because the agents are not real people.
- **Theme:** follows the computer's setting, with a switch in the rail.
- **Still needed in the build:** "Not confirmed since" for work older than an hour, "Cannot read this status" with the reason, the "Paused" and "Finished" states, and long text.
- **Reply text:** `STATUS.md` has no reply field, so write a neutral default: "About [project], [question] My answer: ".
