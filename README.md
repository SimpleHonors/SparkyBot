# SparkyBot

ArcDPS records your Guild Wars 2 WvW fights. SparkyBot uses Elite Insights to read the logs, posts fight summaries to Discord or Twitch, and builds an HTML session report. Optional AI commentary adds the trash talk. Leave it off and you still get the numbers.

Not affiliated with ArenaNet. Barely affiliated with good taste.

![SparkyBot Home screen in a dark theme](docs/screenshots/v2-home.png)

## Install on Windows

1. Download the file ending in `-Setup.exe` from the [latest SparkyBot release](https://github.com/SimpleHonors/SparkyBot/releases/latest). Run the installer, then open SparkyBot to start setup. The Windows download does not require a separate Python installation.
2. To record new fights, enable WvW combat logging in [ArcDPS](https://www.deltaconnected.com/arcdps/). You can also process logs you already have. Choose the folder containing your logs in the setup wizard or Settings.
3. For parsing, install the Windows x64 **.NET Runtime** required by your [Elite Insights CLI](https://github.com/baaron4/GW2-Elite-Insights-Parser/releases/latest). Current CLI versions (v3.33 and later) require [.NET 10](https://dotnet.microsoft.com/en-us/download/dotnet/10.0); older CLI versions can require .NET 8. SparkyBot downloads the parser during fresh setup and the report combiner when first needed, so set up those tools before relying on them offline.

## Before your first fight

**Choose whether to upload your logs.** With Discord fight posting enabled, SparkyBot uploads each qualifying fight’s **original ArcDPS log** to dps.report by default, before it sends the Discord message. To disable those uploads, turn off **Settings → Fight Reports → Upload fights to dps.report and show report links** before processing fights. You can still post the statistics without a hosted link.

- **Discord:** Paste a channel webhook URL into SparkyBot’s Discord settings. Individual fights use the active fight destination. The session report uses the same destination by default, but you can choose another in Settings.
- **Twitch:** Enable Twitch for a shorter fight summary in chat. The session report attachment goes to Discord, not Twitch.
- **Commentary:** AI is off by default. To get commentary, choose a provider or compatible local server and enable AI before processing the fights.
- **Guild setup:** **File → Create Guild Setup File** exports Discord routing. Share it privately with people you trust to post to those channels: it contains working webhook URLs for every configured destination. Members load it with **File → Use Guild Setup File**. It does not contain AI keys, Twitch credentials, player history, or local paths.

## Record fights and build the session report

1. In one-button run mode, click **Start Run** before the raid. The watcher processes new log files after they stop changing; it does not backfill files already in the folder. Use **Process Files** for existing logs. Fights that pass your posting filters can get a Discord summary with KDR, downs, kills, deaths, and damage details.
2. After the last fight, let processing and any commentary you want included finish. Then click **End Run**. Check **Post it to Discord when done** if you want to send the session report. It starts checked and remembers your choice. Clearing it does not undo earlier individual fight posts or log uploads.
3. To build a report manually, open **Fight Summary** in the sidebar, select the fights, and build the report. From that page you can open the HTML locally or post it. A report can be built from the readable fights even if another selected log fails to parse.

SparkyBot posts the overview and HTML file in **one Discord message**. You can edit the report name before posting without renaming the saved copy. If an upload times out, check the channel before trying again. SparkyBot does not automatically resend the file.

SparkyBot sends the full HTML session report directly to Discord by default, including map replay. If the file exceeds 20 MiB, the full report stays on your computer and nothing is posted. Select fewer fights to make a smaller HTML file. To send a ZIP instead, turn on **Settings → Fight Summary → Always zip Discord uploads**.

## Reading the report

One HTML file contains **Simple** for highlights, **Pro** for comparisons and drilldowns, and **Classic** for the original report layout. Simple and Pro embed their interface and report data for local viewing. Classic may fetch external assets. The native views offer Graphite, Midnight, Blackout, and Studio Light skins; the desktop app remembers its own theme separately.

- **Fight replay:** Open a highlight under **Plays of the Session**, or choose a fight. Move the playhead or select an event to see the recorded positions, casts and damage around that moment. A map background appears only when the recording can be placed on it. For additional map positions, interrupt evidence and timing, turn on **Settings → Fight Summary → Extra replay detail from combat logs** and generate a new report. The bundled AxiLog parser reads the selected files locally. It does not replace Elite Insights or upload the files.
- **Squad Synergy:** Compare recurring party lineups, even if their party numbers changed. **Similar matchups** compares fights from the same session. A difference between groups does not prove what caused it.
- **Damage, healing, and support:** Compare totals and rates, including separate rankings for cleanses and boon strips. On smaller screens, open a row’s **Details** for secondary values. Healing and other sections depend on what the logs recorded.
- **Enemy Intel:** Select an enemy color to compare profession composition in fights where that color appeared. Incoming skill pressure, boon strips received, and crowd control received describe **all opponents combined**, not the selected color. In a mixed-color fight, whole-fight totals are not one team’s contribution. Each enemy’s role (support or DPS) is estimated from the skills that enemy cast; when the evidence is weak, the report shows **Role not inferred**. Enemy subgroups are a display grouping, not recorded party membership.
- **Player Compare:** Compare two squad entries with detailed log evidence or exported skill tables. Where available, compare damage, support, healing, observed weapons and consumables, skill shares, frequently used skills, and common consecutive casts. This is not a full rotation replay. A recorded trait trigger is evidence for that trait, not an inspection of the player’s full build.
- **High Scores:** Scores cover the fights in this report only. SparkyBot no longer keeps cross-raid leaderboard history.
- **Wall of Fame:** With AI enabled for report generation, the Wall shows saved final comments that can be matched to the selected fights and identifiable players. Topic labels are inferred from the comment. Old logs without saved commentary do not acquire quotes when you build a report. If a comment finished after you built the report, regenerate it to pick it up.

![Enemy Intel comparing squad and opponent profession averages](docs/screenshots/v222-enemy-intel.png)

## Data and sharing

Parsing and report generation run on your computer. SparkyBot caches parsed fight data locally by default. Shared reports can contain player names, account identifiers, combat statistics, recorded positions and skill casts, and saved commentary.

Discord and Twitch receive the posts you enable. Hosted fight links use the original-log upload described above. AI providers receive derived fight facts and prompt context; speech providers receive the commentary text to synthesize. Playing speech locally does not, by itself, mean it was synthesized locally. AI and speech can use compatible local endpoints. App updates and tool downloads contact GitHub.

## Help, source, and credits

Thanks to darkharasho for [AxiLog](https://github.com/darkharasho/axilog) and the high-resolution AxiBridge map tiles. SparkyBot is an unofficial, non-commercial fan project. Guild Wars 2 artwork remains subject to the [replay map notices](THIRD_PARTY_LICENSES/Battlefields.md), not the application's MIT license.

- [Online help pages](docs/help/README.md)
- [Bugs and feature requests](https://github.com/SimpleHonors/SparkyBot/issues)
- [Community log-tool interoperability and credits](docs/WVW_LOG_TOOL_INTEROPERABILITY.md)

To run from a source checkout on Windows, use 64-bit Python 3.12. From the repository folder:

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe bootstrap.py
```

SparkyBot uses the [Elite Insights CLI](https://github.com/baaron4/GW2-Elite-Insights-Parser) to parse fights and the separately downloaded [GW2 EI Log Combiner](https://github.com/Drevarr/GW2_EI_log_combiner) for session reports. SparkyBot is [MIT-licensed](LICENSE). Third-party components retain their own licenses; see [LICENSES.md](LICENSES.md) and the [Elite Insights notice](THIRD_PARTY_LICENSES/GW2-Elite-Insights-Parser.LICENSE).
