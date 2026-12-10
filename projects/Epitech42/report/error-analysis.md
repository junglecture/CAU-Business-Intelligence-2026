# Error analysis and limits

## Label errors

We checked 50 announcements by hand (`docs/label-check.md`). The rules from the titles were wrong on 6 of them, an error rate of 12%, or 16% if the two close calls go the other way. Every mistake was a real release the rules did not see: three of the 12 major updates in the sample were labelled `other` or `patch`. No news, sale or merch post was taken for a major update in the sample, but we know of at least one case outside it ("The Last Campfire - OUT NOW!", an ad for another game).

These misses matter because of how `impact.py` uses the labels:

- A missed major update counts as an ordinary month. Ordinary months set the usual spread that decides whether a gap is "unusual", so the bar gets higher.
- If a missed update falls in the six months before another update, it bends that update's trend upward, so the gap after it looks smaller.
- A major update labelled `patch` (Helldivers 2's "Patch 1.001.100" is one) can end up in the patch group and lift it.

All three effects make major updates look weaker compared with patches. We think the label errors shrink the gap we found rather than create it. We have not rerun the analysis with corrected labels, since only 50 of the posts were checked.

Helldivers 2 has the weakest labels. Its studio often releases big content under a patch number or a story title, so only 4 of its posts are labelled major. Its results should be read with that in mind.

## One point per month

Steam gives review counts by month, so the whole analysis works month by month.

- Two updates in the same month cannot be told apart. A fix released two weeks after a big update lands in the same month and shares its effect.
- A patch that changes things for a few days disappears in the monthly total.
- The windows of nearby updates overlap. Of the 61 major update months, only 20 have no other major update in the nine months around them. The sign test treats the 61 as independent, which they are not.

## Sales and seasons

Steam runs big seasonal sales in summer and in winter, and studios often put a game on discount when a big update comes out. A sale brings new buyers, and new buyers write reviews. Part of the rise after an update can come from the price. Our data has no price history, so we cannot fully separate the two. We did mark Steam's seasonal sale months (January, June, July, December): big updates in those months beat the trend 71% of the time (14 months), against 70% in other months, so the sale calendar does not explain the result. A discount outside those months would still go unseen.

Seasons work the same way. People play more over the holidays, and a straight line through the six months before an update does not know that. The course's seasonal-naive baseline (repeat the value of the same month the year before) could serve as a second reference.

## Review bombing

Players sometimes post many negative reviews in a short time over something that is not the game itself. Helldivers 2 had one in May 2024, when Sony asked PC players to link a PlayStation Network account. Steam marks such periods as "off-topic review activity" and leaves them out of the review score by default. We did not check whether the monthly counts we download include those reviews. Either way, they make the share of positive reviews jumpy: for Helldivers 2, the gap between the real share and its trend has a spread of 27 points even in ordinary months. A small change in what players think after an update is hard to see under that noise.

## Who is counted

We only see players who write a review, and most players never write one. More reviews after an update means more people took the time to write. We read that as attention, not as a count of players. Steam's player count API only gives the number online right now, with no history, so we could not check the review counts against real player numbers.

## Which games the results cover

The five games are big successes with many reviews and years of updates. That is why we picked them: they give enough data for a trend. The results say nothing about small games, games that just came out, or games with no update history. Within the five, Helldivers 2 has the shortest history (since February 2024) and the weakest labels.

## Data, privacy and running it for real

- The announcements come from the official Steam Web API. The monthly review counts come from a public Steam page that has no documentation. Steam can change it or remove it at any time. We saved a dated snapshot (17 November 2026), so the analysis can be rerun on the same data.
- We keep no personal data: monthly counts and post titles only, with no user names and no review texts.
- The dashboard runs on a laptop and reads the saved snapshot. The "Any Steam game" page is the exception: it asks Steam live, so its numbers change from day to day and our tests do not cover them. A studio using it day to day would depend on that undocumented page and could lose its data without warning.

## What we can and cannot claim

Comparing each update with the game's own trend, and major updates with patch months, is not a controlled test. We can say that reviews rose after big updates more often than after patches. We cannot say the updates caused the rise.
