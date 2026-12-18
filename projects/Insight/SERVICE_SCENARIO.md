# Service scenario

Written in response to the professor's second point, 27 November 2026:
*"for better understanding, please consider to make some service scenario !!!"*

Every number below is from our own results (`bi_out/panel.csv`), not invented.

---

## The user

**Ms. Park, guide planning team, Seoul Tourism Organization.**

Four times a year she decides which places go into the visitor guides her team
publishes in English, Korean, Chinese, Japanese and Vietnamese. She is not an
analyst. She has an afternoon, not a week.

## What she does today

She opens last quarter's guide, looks at which places are being talked about
most, and keeps roughly the same list. The Vietnamese guide is the English
guide, translated.

She has no way to tell the difference between a place people **talk about** and
a place people **go to**. So she promotes whatever is loud.

## The moment the service is used

**Tuesday afternoon. She is assembling next quarter's Vietnamese guide.**

She opens the dashboard and sets the language to Vietnamese.

**1. She sees two rankings side by side.**

| Ranked by visit intention | Ranked by mention count |
|---|---|
| Namdaemun Market, 20.8% | Myeongdong, 261 comments |
| Gwangjang Market, 8.3% | Gyeongbokgung, 167 |
| Lotte World, 8.1% | Hongdae, 120 |

**Gwangjang Market is in the intention list but not the mention list.** By the
old method she would not have promoted it. One in twelve Vietnamese commenters
on that place says they are planning to go.

Meanwhile **N Seoul Tower** is in the mention list but not the intention list.
People talk about it; fewer say they will go.

**2. She checks what to warn Vietnamese readers about.**

The friction table shows Myeongdong at 21% for Vietnamese: one comment in five
reports a practical problem. It goes in the guide with a warning, not without.

**3. She switches to Chinese to start that guide.**

The whole page changes. The ranking is different, and so is the friction:
Gwangjang Market shows **48% friction for Chinese readers against 20% for
English ones**.

The dashboard flags that figure, and she should read the flag. Nearly half of
those Chinese comments come from one viral video, so the 48% reflects that
upload as much as the market. Capping each video at 100 comments brings it to
34%, still clearly above the English 20%. The direction holds at every cap we
tried; the size does not. She can trust that Chinese visitors report more
friction here, not that they report twice as much.

That one click is the service. The Chinese guide cannot be the English guide
translated, because Chinese visitors are not running into the same problems.

## What changes because of it

| | Before | After |
|---|---|---|
| Ranking basis | mention count | intent share, per language |
| Vietnamese guide | translated from English | built from Vietnamese evidence |
| Warnings | one set for everyone | per language, from that market's own complaints |
| Places promoted | the loud ones | includes quiet ones with high intent, e.g. Gwangjang Market |

She finishes in an afternoon, and can say which evidence produced each choice.

## Why she can trust it

- The labels were checked by three people: Fleiss' kappa 0.935 to 0.978
- The classifier matches human labels at macro-F1 0.684 across 400 comments
- Intent share still predicts later post-visit comments after mention volume is
  controlled for: Poisson coefficient +3.53, p = 0.014 with robust standard
  errors, or p = 0.050 clustered by place. Borderline, not significant
- The language rankings genuinely differ: mean Jaccard overlap 0.30, so about
  seven of ten places differ between any two languages

## What the service does not claim

**It does not replace mention count for predicting raw popularity.** Ranking by
mentions correlates better with total post-visit comments (Spearman 0.63 against
0.40). Intention adds information that volume does not carry, but it is not a
drop-in replacement. In practice Ms. Park should read both columns, which is
exactly why the dashboard shows both.

**It does not know nationality.** Language is the language someone chose to
write in. English in particular is a mixed group.

**It is a quarterly planning aid, not a live monitor.** It reads 24 months of
comments, split into two periods.
