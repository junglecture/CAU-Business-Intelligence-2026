# Labelling Protocol

Read this once before you start. Do not change the rules while labelling. If a
rule turns out to be wrong, finish the batch, then we fix the rule and relabel
from the start. Changing rules mid-way makes the agreement score meaningless.

## What we are doing

Each comment gets four yes/no judgements. A comment can be more than one type,
or none at all.

Put `1` for yes and `0` for no. Never leave a cell blank.

These definitions are copied from the classifier prompt in
`method_pipeline.py`. They must stay identical, because we are measuring
whether the machine matches us.

| Label | Means |
|---|---|
| **hype** | Aesthetic praise only |
| **intent** | Plans or asks about a future visit |
| **friction** | A practical obstacle: cash only, queues, directions, language |
| **post_visit** | The author says they already visited |

## The four labels in detail

### hype
Praise with no plan and no practical content. "So pretty", "amazing video",
"I love this".

Praise of the **video or the creator** also counts as hype. We are measuring
attention, and a compliment to the channel is still attention with no demand
behind it.

**Thanks and politeness are not praise.** "Thank you", "thanks for sharing",
"have a nice day", "good morning" → all zeros. See boundary case 13, which is
the single most common source of disagreement.

### intent
The author indicates they may go, or asks something that only matters if you
are going.

Counts: "going next month", "I'll go when I visit Seoul", "what's the name of
that shop?", "is it open on Mondays?"

Does **not** count: "I want to go someday", "I wish I could go". See the
boundary cases below.

### friction
Any practical problem, obstacle, warning, or caution. It does not need to have
happened to the author.

Counts: "cash only", "the queue was two hours", "no English menu", "watch the
signs so you don't get lost", "it's slippery and you can get hurt", "the rides
take too long".

Price complaints count as friction. "That's really expensive" is a practical
obstacle.

### post_visit
The author states they have been there. Past tense about their own visit.

Counts: "I went last week", "I went about 5 times when I was young", "I went to
Tongin Market before".

Does **not** count: someone else went, or the author watched the video.

## Boundary cases — decide these the same way every time

These are the ones where people disagree. The ruling is fixed.

**1. Vague wishes are not intent.**
"I want to go someday", "I wish I could go to Korea", "I hope to visit one day"
→ hype if it is praise-like, otherwise all zeros. **Not intent.**
Reason: there is no plan. Intent must point at an actual future visit.

**2. A question about practical detail is both intent and friction.**
"Going next month, is it cash only?" → intent 1, friction 1.
The question implies a visit, and it names an obstacle.

**3. A question alone, with no stated plan, is still intent.**
"What's the name of the cheesecake shop?" → intent 1.
Reason: you only ask that if you might go.

**4. Past visit plus a problem is both.**
"I went last week, the queue was terrible" → post_visit 1, friction 1.

**5. Praise plus a plan is both.**
"Beautiful! I'm going in March" → hype 1, intent 1.

**6. Recommending a place to others is not intent.**
"If you have time, I recommend Gyeongju" → all zeros, unless the author also
says they went (then post_visit).
Reason: the author is not the one visiting.

**7. Warnings for other people are still friction.**
"Don't eat at the street stalls", "watch the signs so you don't get lost"
→ friction 1.

**8. Comments about the video, the creator, or the editing.**
Praise → hype 1. Questions about editing or filming → all zeros.
"How did you film 6:40?" → all zeros. It is not about visiting.

**9. Off-topic comments get all zeros.**
Politics, credit ratings, football scores, arguments between commenters.
No label. Do not try to force one.

**10. Emoji-only or meaningless text gets all zeros.**
"WWH", "❤❤❤", a string of flowers. All zeros.

**11. Living in Korea is not post_visit.**
"I live in Seoul and I felt like I was travelling with you" → all zeros.
post_visit means a visit to the place in the video.

**12. If you genuinely cannot tell, use all zeros and write why in `notes`.**
Do not guess. A note is more useful than a wrong label.

**13. Pure thanks and politeness are all zeros. Not hype.**
This is the rule people get wrong most often, so read it twice.

All zeros:
- "Thank you!!"
- "Thanks for sharing."
- "Thank you for the video! Have a wonderful day!"
- "Grateful ❤ thank you 😊"
- "Have a good day today too, thank you"
- "감사합니다", "ありがとうございます", "謝謝分享", "Cảm ơn bạn"

hype = 1:
- "Thanks, beautiful video!" → thanks **plus** praise
- "So pretty!"
- "Your editing is amazing"
- "The most beautiful temple in Seoul, thank you for sharing"

The test: **remove the thank-you. Is there praise left?**
If nothing is left, it is all zeros. If praise remains, it is hype.

Reason: hype is supposed to measure attention to the *place*. Politeness to the
uploader is not that. Without this rule hype swallows a large share of the
dataset and stops meaning anything.

## How to work

1. Read the comment. For the foreign sheet, read the `english_translation`
   column.
2. Ask the four questions in order: praise only? future visit? practical
   problem? already went?
3. Fill all four cells with 1 or 0.
4. Move on. Do not go back and revise earlier rows after you have learned
   something new. That biases the sample. Write a note instead.

Do not discuss individual comments with each other while labelling. The whole
point is that we label independently. Discuss afterwards.

Expect about one hour for 300 comments.

## The two sheets

**`sheet_en_300.csv`** — 300 English comments.
Labelled by **all three of us**, independently. This is the one that produces
the agreement score, so nobody can skip it.

**`sheet_foreign_100.csv`** — 25 each of Korean, Japanese, Chinese,
Vietnamese, with an English translation column.
Labelled by **Cresen only**. This checks whether the classifier works outside
English. It gives accuracy per language, not an agreement score.

## File naming when you are done

Save as `labels_en_<yourname>.csv`, for example `labels_en_cresen.csv`.
Do not rename, reorder, or delete rows. The `id` column is what links
everything together.
