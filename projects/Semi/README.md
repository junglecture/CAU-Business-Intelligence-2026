# Semi

**Business Intelligence — Fall 2026 · Chung-Ang University**

## Project overview

**GlobalStream: Cross-Country Streaming Analytics & Cultural Intelligence**

When video-on-demand streaming platforms expand internationally, they encounter a severe cross-border cold-start problem: licensing foreign content catalogs costs millions of dollars, yet platforms lack local historical watch logs to make relevant recommendations. Furthermore, cultural preferences vary greatly across borders, causing domestic hits to frequently flop overseas.

GlobalStream is an executive Business Intelligence decision-support workbench that analyzes international viewing patterns to assist two core decisions:

1. **Catalog Licensing & Syndication:** Identifying culturally compatible markets (e.g., France and Switzerland) to syndicate regional catalog rights safely.
2. **Content Export Strategy:** Tracking cross-border title velocity to prioritize marketing spend for local shows with global breakout potential.

### Methodology & Core Results

- **Two-Tier Data Strategy:** Combines official Netflix weekly Top 10 viewership data across 90+ countries with an empirical field survey of international students (France, Denmark, Korea, China).
- **National Profiles:** Shows a clear format divide—East Asian markets dedicate over 65% of top charts to serialized TV shows, whereas European markets exhibit faster film rotation.
- **Bilateral Jaccard Similarity:** Uses set overlap over historical Top 10 rankings to quantify cultural catalog compatibility between country pairs.
- **Audience Ground Truth:** Reveals that over 75% of viewers discover foreign content via social media buzz (TikTok, Instagram) and friends rather than default platform carousels, with a strong European preference for original audio with subtitles.

### Project & File Structure

```text
SEMI/
├── data/
│   ├── all-weeks-countries.csv        # Official Netflix Tudum Top 10 dataset across 90+ countries
│   ├── survey_responses.csv           # Field survey ground truth responses from international students
│   ├── netflix_country_summary.csv    # Aggregated table by country, show title, format, and weeks in chart
│   ├── country_similarity_matrix.csv  # Precomputed pairwise Jaccard cultural similarity scores
│   ├── global_streaming_data.csv      # Macro benchmark metrics for global streaming markets
│   └── clustered_streaming_data.csv   # Segmented country clusters based on viewing behaviors
├── documentation/                     # Presentation slides (HTML) and formal IEEE LaTeX report files
├── src/
│   ├── data_processing.py             # Data ingestion, Latin-1 fallback parsing, and PII anonymization
│   ├── analysis.py                    # Jaccard similarity engine and network flow modeling
│   └── country_metadata.py            # Country name normalization and geographical mapping utilities
├── app.py                             # 4-level interactive Streamlit decision dashboard
├── GlobalStream_Notebook.ipynb        # Jupyter Notebook for exploratory data analysis and prototyping
├── requirements.txt                   # Pinned Python package dependencies
├── .gitignore                         # Excludes virtual environments and cache directories
└── README.md                          # Project documentation and execution instructions
```

## Code and reproducibility

### Prerequisites

- Python 3.10+
- Dependencies listed in `requirements.txt` (pandas, plotly, streamlit, networkx, scikit-learn)

### Running the Project

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate       # On Windows: .\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Re-process data pipelines
python src/data_processing.py
python src/analysis.py

# 4. Launch the interactive dashboard
streamlit run app.py
```

Open <http://localhost:8501> in your browser to interact with the platform.

## Deliverables

- **Proposal:** Week 15 project topic, research questions, and 4-week implementation milestones.
- **Source code / notebooks:**
  - `src/data_processing.py`: Ingestion, encoding handling (Latin-1 fallback), and PII anonymization.
  - `src/analysis.py`: Jaccard similarity and network analytics.
  - `src/country_metadata.py`: Geographic and regional metadata mapping.
  - `app.py`: Interactive 4-level Streamlit decision platform.
  - `GlobalStream_Notebook.ipynb`: Exploratory data analysis notebook.
- **Presentation:** Located in `documentation/` (`presentation_finale.html`, 16:9 widescreen interactive slide deck).
- **Final report:** Located in `documentation/` (`report_ieee.tex`, IEEE conference standard LaTeX report).

## Data and licensing

Only include data and materials that may be shared in this repository. Do not commit credentials or sensitive personal information.

- **Official Netflix Viewership Database (`data/all-weeks-countries.csv`):** Publicly released weekly Top 10 viewership data by Netflix Tudum, utilized strictly for non-commercial academic research.
- **Field Audience Survey (`data/survey_responses.csv`):** Collected with participant consent and completely anonymized. All timestamps, names, emails, and personal identifiers have been removed.
- **AI Use Disclosure:** Google Gemini was used for code refactoring, document structuring, and drafting report sections. All data pipelines, mathematical formulas, and empirical findings were independently verified by the student team.
