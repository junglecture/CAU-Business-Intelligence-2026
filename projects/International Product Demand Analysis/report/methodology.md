# Methodological decisions

`PROJECT.md` records the final v4 methodology. The executable configuration and frozen protocol define the experiment. These choices resolve implementation details without selecting rules from final test outcomes.

| Decision | Rationale and consequence |
| --- | --- |
| Distinct order/product interactions | Binary popularity and hit rate describe baskets. Repeated valid lines contribute quantity/value once per recorded occurrence. |
| Anonymous purchases retained | Missing customer IDs restrict customer models, but do not invalidate otherwise valid purchases. |
| Stable complete-order key | Invoice-country-customer conflicts and source timestamps are audited; one canonical timestamp keeps the complete key in a single partition without imputing identity. |
| Administrative code exclusion | An explicit exclusion list separates known postage, discount, fee, test and adjustment codes from merchandise. Unusual DCGS, PADS and SP codes are inspected rather than removed by a blanket numeric-code pattern; the quality report records decisions and affected counts. |
| Historical catalog/transforms | Descriptions, eligibility, profiles, communities and activity filters use input before the explicit exclusive cutoff. |
| Unseen primary targets retained | Removing purchases outside the catalog would inflate the assortment's measured future representation. |
| Shared hybrid selection | Adequately supported validation markets contribute equally. Predefined ties favor adaptive stronger global shrinkage. |
| Community feasibility versus performance | Silhouette, group support and seed stability are separate checks. Labeled fallbacks are not evidence of behavioral success. |
| Independent prediction tasks | Personalized discovery and hidden basket targets have different contexts from fixed featured-market slots. |
| Paired customer bootstrap | Identified repeat customers may contribute dependent orders across markets/periods. Unobservable anonymous dependence is disclosed. |
| Frozen origin eligibility | Refit counts can update with permitted history, while test activity cannot create eligibility or change the selected strategy. |
| Complete-order history restrictions | Omitted local orders are removed from global statistics, communities and catalogs as well as local methods. These are simulated information constraints, not causal interventions. |

The original policy's one-percentage-point threshold and data-support requirements are operational assumptions, not measured financial break-even costs. Market associations are exploratory. Only completed configurations are interpreted; unavailable cells retain explicit reasons.


## Revised analysis

The principal comparison includes all target markets and explicit fallbacks; direct applicability is a separate diagnostic. Equal-market macro pools periods within markets before equal weighting, alongside original order-weighted micro, UK-only, non-UK and support-group outcomes. A separate global baseline excludes UK training purchases.

The original monthly-stability policy remains a baseline. The paired-shrinkage policy and its mean-only sensitivity use the settings declared in `revision_methodology.md`. Hindsight regret uses only the same global/local/hybrid policy action set. Continuous related-market purchasing and greedy basket coverage remain separate comparisons, without assuming that collective methods improve results.

Macro bootstrap replicates retain the fixed market universe. A replicate missing a market is undefined, and an interval with fewer than 95% valid replicates is unavailable. Bounds for low-support groups are withheld. Point estimates remain defined independently of interval availability. Customer clusters preserve dependencies across periods; anonymous orders are singletons. Pointwise and approximate simultaneous bounds remain exploratory, not proof of external commercial generalization.

TheLook uses gross delivered baskets at the last observable creation/delivery time, including later returns. The local schema/relationship audit and placed-intent sensitivity document dataset semantics. Individual historical product profiles are excluded from demonstration artifacts at generation and publication.
