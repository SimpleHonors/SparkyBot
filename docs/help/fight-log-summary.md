# Fight Summary — making and reading the Combined Fight Log Summary

The **Fight Summary** sidebar page (`Ctrl+R`) builds a session report you can share with your guild. By default, SparkyBot sends the full HTML file directly to Discord, including map replay.

In one-button mode you'll rarely need this page — **End Run** on [Home](home.md) builds the same report for you. Come here when you want to hand-pick fights or rebuild an older session.

## Picking fights

- **Quick pick chips** — **Last 12 hours**, **Today**, **All**, **None** tick the matching fights in one click.
- **The fight list** — every processed fight in your log folder, with **Date**, **Fight**, and **Size** columns. Click a fight to tick it; hold **Shift** and click to tick a whole range. Click a column heading to sort. A counter shows "N fights found · M selected".
- **No fights here yet** — if the list is empty, add your `.evtc` or `.zevtc` files first; SparkyBot will process them, then they show up here. The **Add fight files...** button jumps to [Process Files](process-files.md).

## Building the report

- **Report name (optional)** — leave blank for the default: `Combined Fight Log Summary <date> (<n> fights)`.
- **Make fight summary** — the big button. Progress shows as "Reading fight X of Y…", "Crunching the numbers…", "Building your page…", ending with "Done! … is ready."
- **Open the report** — opens the finished page in your browser.
- **Post to Discord** — sends the overview and file together to the channel chosen under **Settings → Discord → Fight Summary**. You can change the name before posting. The original report stays in the output folder.
- **Show details** — appears after a problem; shows the full error text (selectable, so you can copy it).

## Reading the report

Open the HTML file locally or download it from Discord. If the sender selected **Always zip Discord uploads**, extract the HTML file first. Simple and Pro work offline. Classic can load external assets.

- **Simple** shows the highlights. **Pro** adds detailed comparisons. Switch views at the top of the report.
- **Plays of the Session** — choose **Watch this moment** to jump to a highlight. Open a fight to scrub the timeline, follow a player or jump to a down, death or recovery. Some fights have only relative positions, not enough data to place players on the terrain. For more detail, turn on **Extra replay detail from combat logs** in **Settings → Fight Summary** and rebuild the report.
- **Squad Synergy** compares recurring parties. The same five players can stay together even when their party number changes. **Similar matchups** compares fights with similar conditions, not the cause of a win or loss.
- **The Classic view** groups stats per fight and for the whole session: overview, damage output, support, defense, leaderboards, and more. Use the tab menu inside the page to move around.
- **Poison Coverage tab** — included when **Settings → Fight Summary → Include poison coverage page in the report** is on. It shows who kept poison on the enemy (poison reduces enemy healing by a third): a bubble chart plus a sortable table of every applier with **Hits**, **Apps/min**, and **Output/sec**. Note: Relic of the Demon Queen is not tracked by the parser and is excluded.

## Common problems

- **"No fights selected."** — tick fights in the list or use the quick picks, then press the big button again.
- **"Done! … — but N fights couldn't be read and were left out."** — a few logs were unreadable (usually cut-off files from a crash). **Show details** lists exactly which; the rest of the report is fine.
- **"Something went wrong sending to Discord"** — check the channel first. If the file is missing, check your connection and the webhook under **Settings → Discord** before trying again. A timeout does not prove the post failed.
- **Report too big for Discord** — if the HTML file exceeds 20 MiB, SparkyBot keeps the full report locally and posts nothing. Select fewer fights for a smaller HTML report, share the saved file directly, or turn on **Settings → Fight Summary → Always zip Discord uploads** to send a ZIP.
- **Reports build slowly** — turn on **Settings → Fight Summary → Fast reports (reuse live fight data)**; reports then reuse analysis SparkyBot already did after each fight.
- **No Poison Coverage tab** — enable it in **Settings → Fight Summary**, then build a new report; it isn't added to already-built pages.

### Refreshing the file list

The file list loads in the background. Use **Refresh** to check again for newly arrived logs. A failed or incomplete scan is not treated as an empty folder; retry after the folder is available. Refresh does not parse logs or generate a report.

Poison Coverage remains under Pro → DPS → Condition Damage. It uses explicit poison hit counts; unmeasured output is kept separate from measured zero. Enemy food and utility observations are grouped with validated coverage counts.
