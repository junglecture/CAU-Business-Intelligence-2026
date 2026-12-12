# Error analysis – test months September–October 2025

Model B (Random Forest with weather) unless stated. Made by `src/13_error_analysis.py` from `results/predictions_test.csv`.

## 1. The 10 biggest misses (station and hour)

departures = real pickups that hour. precipitation_mm is the rain in that hour; rain_day is whether the whole day had at least 1 mm. We can only see the weekday, the hour, the weather and public holidays; events are not in our data.

| rank | station_name | date | weekday | hour | departures | pred_B | pred_baseline | precipitation_mm | temperature_c | is_holiday | rain_day |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Skøyen | 2025-09-02 | Tuesday | 16 | 29 | 6.1 | 6.1 | 0.0 | 19.2 | 0 | 1 |
| 2 | Fagerheimgata | 2025-09-29 | Monday | 8 | 24 | 8.7 | 7.4 | 0.0 | 12.0 | 0 | 0 |
| 3 | Olaf Ryes plass | 2025-09-09 | Tuesday | 8 | 24 | 9.1 | 8.5 | 0.0 | 15.8 | 0 | 0 |
| 4 | Bak Niels Treschows hus nord | 2025-09-25 | Thursday | 16 | 17 | 2.1 | 2.4 | 0.0 | 15.2 | 0 | 0 |
| 5 | Sognsveien | 2025-09-04 | Thursday | 19 | 16 | 1.1 | 0.5 | 0.0 | 17.4 | 0 | 1 |
| 6 | Stavangergata | 2025-10-06 | Monday | 8 | 21 | 6.1 | 4.6 | 0.0 | 7.0 | 0 | 0 |
| 7 | John Colletts plass | 2025-10-14 | Tuesday | 20 | 15 | 0.4 | 0.9 | 0.0 | 9.8 | 0 | 0 |
| 8 | Bislett Stadion | 2025-10-06 | Monday | 8 | 18 | 3.5 | 3.3 | 0.0 | 7.0 | 0 | 0 |
| 9 | Sagene bussholdeplass | 2025-09-09 | Tuesday | 8 | 16 | 2.2 | 1.2 | 0.0 | 15.8 | 0 | 0 |
| 10 | Bentsebrugata | 2025-09-10 | Wednesday | 8 | 19 | 5.5 | 3.6 | 0.0 | 16.8 | 0 | 0 |

## 2. Stations with the biggest errors (top 10)

MAE_B_relative = MAE divided by the station's mean pickups per hour.

| station_name | mean_pickups_per_hour | MAE_B | MAE_baseline | MAE_B_relative |
|---|---|---|---|---|
| Olaf Ryes plass | 2.11 | 1.38 | 1.56 | 0.65 |
| Alexander Kiellands Plass | 2.67 | 1.37 | 1.46 | 0.51 |
| Marcus Thranes gate | 2.25 | 1.36 | 1.47 | 0.60 |
| Ringnes Park | 2.77 | 1.35 | 1.40 | 0.49 |
| Torggata | 2.10 | 1.35 | 1.41 | 0.64 |
| Helga Helgesens plass | 2.42 | 1.28 | 1.40 | 0.53 |
| Mølleparken | 1.82 | 1.22 | 1.22 | 0.67 |
| Sukkerbiten | 1.43 | 1.21 | 1.54 | 0.85 |
| Vår Frelsers gravlund | 2.22 | 1.18 | 1.31 | 0.53 |
| Fagerheimgata | 1.83 | 1.18 | 1.30 | 0.65 |

## 3. Possibly empty stations

Daytime hours (07–21) at the 50 busiest stations with 0 pickups, and the hours where model B expected 3 or more. Trips only show met demand, so 0 pickups at a busy station may mean it was empty. This is a sign, not proof.

| measure | value |
|---|---|
| daytime_hours_at_50_busiest | 44,041 |
| hours_with_0_pickups | 13,683 |
| share_with_0_pickups_pct | 31.1 |
| hours_with_0_while_B_expected_3_or_more | 296 |

Stations with the most such hours:

| station_name | hours |
|---|---|
| Olaf Ryes plass | 23 |
| Aker Brygge 2 mot Rådhusplassen | 18 |
| Sukkerbiten | 18 |
| Bislett Stadion | 15 |
| Marcus Thranes gate | 12 |
| Sjøsiden 1 ved trappen | 12 |
| Majorstua skole | 12 |
| Hans Nielsen Hauges plass | 10 |
| BI Nydalen | 9 |
| Tøyen skole | 9 |

## 4. Busy vs quiet stations, centre vs outer areas

Distance in a straight line from Oslo Central Station.

| busy | stations | mean_pickups_per_hour | MAE_baseline | MAE_B | MAE_B_relative | bias_B |
|---|---|---|---|---|---|---|
| 50 busiest | 49 | 1.537 | 1.147 | 1.039 | 0.676 | 0.088 |
| other stations | 219 | 0.581 | 0.627 | 0.579 | 0.998 | 0.019 |

| distance | stations | mean_pickups_per_hour | MAE_baseline | MAE_B | MAE_B_relative | bias_B |
|---|---|---|---|---|---|---|
| under 2 km | 142 | 0.862 | 0.778 | 0.714 | 0.828 | 0.049 |
| 2–4 km | 104 | 0.687 | 0.692 | 0.642 | 0.934 | 0.006 |
| over 4 km | 22 | 0.364 | 0.483 | 0.426 | 1.169 | 0.042 |

## 5. Days won on the city's daily total

The day's forecast of the city's total pickups is closer to the real total.

| B closer than | all days | rainy days | dry days |
|---|---|---|---|
| baseline | 52 of 61 | 17 of 19 | 35 of 42 |
| model A | 52 of 61 | 18 of 19 | 34 of 42 |
