# Checking the labels by hand

The rules in `config/label_rules.json` label each announcement from its title only. To see how often they get it wrong, we took 50 announcements, 10 per game, with a fixed random seed:

```
python src/check_labels.py sample
```

For each one we opened the post on Steam and read what it actually says, then wrote the real label in the `hand_label` column of `data/label_check.csv`:

- `major`: a content update that is out
- `patch`: a fix or a small version step
- `other`: anything that is not a release (news, streams, sales, merch, awards, teasers)

The `note` column explains every case where we disagree with the rules or were unsure. Then:

```
python src/check_labels.py score
```

## Result

The rules got 44 of the 50 right. That is an error rate of 12%.

| by hand ↓ / by the rules → | major | other | patch |
|---|---|---|---|
| major | 9 | 2 | 1 |
| other | 0 | 24 | 0 |
| patch | 0 | 3 | 11 |

All six mistakes go the same way. Each one is a real release that the rules did not recognise. None of the news posts, sales or merch posts was taken for an update, and all 9 posts the rules called `major` really were major updates. The rules did miss 3 of the 12 major updates in the sample, though.

## The six mistakes

| Game | Title | Rules | By hand | Why |
|---|---|---|---|---|
| Helldivers 2 | Patch 1.001.100 | patch | major | The title says patch, the post lists a big overhaul and a new Galactic War feature |
| No Man's Sky | Development Update - 1.59 | other | patch | A development blog that ships version 1.59 |
| No Man's Sky | No Man's Sky Visions | other | major | Free content update, posted the day before it came out |
| No Man's Sky | No Man's Sky Expeditions Update | other | major | The post says it launches that day |
| Stardew Valley | v1.11 | other | patch | Bug fix release after 1.1 |
| Stardew Valley | Stardew Valley available to play in 7 languages! | other | patch | Version 1.2: translations and fixes, no new content |

The Helldivers 2 case is the pattern already described in `docs/method.md`: that studio often ships big content under a patch number.

## Close calls

Two posts are labelled the same way by the rules and by us, but the call could go either way:

- Helldivers 2, "Machinery of Oppression: 6.2.2": we said patch, but the post mentions new planets.
- Stardew Valley, "1.6.9 Update Now Available": we said major because the post has a "new content" section, even though 1.6.9 is a small version step.

If both went the other way, the error rate would be 16%.

## How far to trust this

- 50 posts is a small sample, and only 12 of them are major updates. "9 out of 9" does not prove the rules never call something major by mistake. `docs/method.md` already has one counterexample outside the sample: "The Last Campfire - OUT NOW!" is an ad for another game on the No Man's Sky page, and the rules label it major.
- `docs/method.md` asks the person labelling not to look at `rule_label`. Both columns sit in the same file, and we saw them while labelling. That could have pulled some close calls toward the rules.
- "No Man's Sky Visions" was posted one day before the update went out. We count it as major because the release falls in the same month, and the analysis works month by month.
