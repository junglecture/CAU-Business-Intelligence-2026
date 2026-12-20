# Hotel Recommendation for Travelers

**Team Rage Against the Machine**
Business Intelligence · Fall 2026 · Chung-Ang University

## Project Overview

This prototype helps travelers decide which accommodations to shortlist within a budget. It compares two rankings of the same eligible properties, one by lowest price and the other by highest guest rating. Travelers can see how the average price and rating change across the two shortlists. The web interface supports eight destinations, budget and bed-count filters, a minimum-review filter, and Top 3, 5, or 10 results.

## Code and Reproducibility

The demo uses Python 3.10 or later and the Python standard library.

1. [Download `booking-listings.csv`](https://huggingface.co/datasets/BrightData/Booking.com-Listings/resolve/main/booking-listings.csv) and save it as `src/booking-listings.csv`.
2. From the project folder, run the commands below. On Windows, you can also open `src/start_demo.bat`.

   ```sh
   cd src
   python hotel_demo.py booking-listings.csv
   ```

3. Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/) in a browser. Keep the terminal running while using the demo.

**Reproduce the Tokyo example.** Choose Tokyo, set the budget to USD 140, choose Top 3, and leave both bed count and minimum reviews unrestricted. Compare the two ranking modes using the results panel.

| Ranking | Average Top 3 price | Average Top 3 guest rating |
|---|---:|---:|
| Lowest price first | USD 50.67 | 7.23/10 |
| Highest guest rating first | USD 114.00 | 9.37/10 |

To see the minimum-review filter in action, switch to Seoul, set the budget to USD 70, select highest guest rating first, and change Minimum reviews from Any to 20.

## Deliverables

| Item | Contents |
|---|---|
| Project proposal | [Project proposal (PDF)](deliverables/Project_Proposal.pdf) |
| Source code | [Python source and Windows launcher](src/) |
| Presentation and demo | [Presentation (PPTX)](deliverables/Hotel_Recommendation_Presentation.pptx) and [demo video (MP4)](deliverables/Hotel_Recommendation_Demo.mp4) |
| Final report | [Final report (PDF)](deliverables/Hotel_Recommendation_System.pdf) |

## Data and License

The prototype uses the free-cancellation subset of Bright Data’s Booking.com Listings. The CSV contains 74,903 historical offers, 35 fields, and 64,732 unique property IDs. The demo compares USD quotes for February 27–28, 2025, for two adults and one room. Use the publisher’s download link to obtain the data and check the listed terms before redistributing the CSV. [Dataset and terms](https://huggingface.co/datasets/BrightData/Booking.com-Listings)
