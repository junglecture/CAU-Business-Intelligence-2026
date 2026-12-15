# Demo video — script (C11, #32)

About 4 minutes. Screen recording of the dashboard and the repository, with
voice-over. Record at 1920×1080, browser zoom 100%, dark mode off.

**Before recording**

```bash
cd projects/YKK
.venv/bin/python -m src.model          # refresh the 14-day plan for today
.venv/bin/streamlit run app.py         # http://localhost:8501
```

Check that no red SYNTHETIC DATA banner shows. If it does, stop: the video
must not show mock numbers.

| # | Time | Screen | Say |
| --- | --- | --- | --- |
| 1 | 0:00–0:20 | Slide 1 (cover) | “We are team YKK. A Seoul bike operator plans maintenance and rebalancing crews two weeks ahead. We built a calendar that tells the planner which of the next 14 days will be quiet and which busy, and we tested whether the weather really helps.” |
| 2 | 0:20–0:45 | Slide 5 (H1 bar chart) | “On the last 12 months, never seen in training, gradient boosting with the weather misses by 16,600 rentals a day, against 21,200 for the same-weekday-and-month average: 22% less error. Ridge barely beats the baseline, so the gain needs a non-linear model.” |
| 3 | 0:45–1:30 | Dashboard, tab **14-day plan** | Point at the legend, then two days. “Each day shows a demand index, 100 being a typical day of the past year, and an 80% range. Under 85, MAINTAIN: send maintenance. Over 115, REINFORCE. Today, in December, most days are quiet; Christmas is the quietest, at 36.” Scroll to the chart and the flagged-days table. Open **Sources and limits**. |
| 4 | 1:30–2:15 | Tab **What-if weather** | Move the temperature slider to +8 °C, then the rain slider to 15 mm. “A 14-day forecast is uncertain, so the planner can test it. Warmer but rainy: the same model re-flags the days, and the four that change are ringed. The plan itself does not move.” Remove a few days from **Apply to** to show it works on single days. |
| 5 | 2:15–3:05 | Tab **Replay a past fortnight** | Default date (30 Aug 2025), then pick a January date. “Would the calendar have been right? The model is trained only on the years before, then predicts a fortnight of the test year. Ten flags out of fourteen right, against nine for the baseline, and a much better order of days. It also shows a limit: in September the level is too high; the busy days are still the right ones.” |
| 6 | 3:05–3:40 | GitHub repository: `projects/YKK/README.md` (run table), `CONTRACTS.md`, the issue list | “Everything is reproducible from the README: the data is downloaded from source, each role owns its files, and the roles meet through two frozen CSV files. Each task was an issue.” |
| 7 | 3:40–4:00 | `reports/model_card.md`, then slide 12 | “The model card gives owners, a monthly retraining, and a stop rule: if the model ever falls below the baseline, the planner goes back to the calendar alone. The tool ranks days; the planner decides.” |

**After recording.** Check the sound, cut dead time, export MP4, and link it
in the README under “Run”.
