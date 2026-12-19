# data_public: the four public tables the models read

Copies of four tables from the team's public evidence bundle (`KBeauty_PublicEvidence_v3`),
kept here so the code and the scheduled collection job run without the full bundle.
All four are country-level summaries. None contains individual responses, comments or service data.

| File | What it is | Source |
|---|---|---|
| `4_reference/hofstede_6d_target_countries.csv` | Hofstede 6-D culture scores for the target countries | Geert Hofstede, dimension data matrix (2015 version), geerthofstede.com |
| `6_culture_wvs/wvs7_country_values.csv` | Country means of two value indices (emancipative, secular) | World Values Survey Wave 7, Cross-National Data-Set v6.0 (2024), doi:10.14281/18241.24 — means computed by the team; the raw data is not redistributed |
| `5_verification/kvs_raw_beauty_medical_by_country_adjusted_2024_2025.csv` | Beauty and medical participation rates by country of residence, sex- and age-adjusted | International Visitor Survey 2024–2025, Ministry of Culture, Sports and Tourism / KCTI — re-analysis by the team |
| `2_medical_plastic_skin/datalab_medical_lift_by_nationality.csv` | Card-spend lift by nationality and medical department | Korea Tourism Organization DataLab (medical tourism) |

**Before publishing this folder outside the team repository**, check each source's terms of use
(attribution is required for all four; the World Values Survey forbids redistributing its raw data files,
which these are not).

When the full bundle is present in `data/KBeauty_PublicEvidence_v3/`, the code reads the bundle and ignores this folder.
