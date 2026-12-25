# AI Impact Map

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25626408.svg)](https://doi.org/10.5281/zenodo.25626408)

**What does AI do to your job?** Scores and a jobs outlook to 2030 for 548 occupations in the Netherlands, United States, United Kingdom, Germany and France. Open data, free API, no key.

[Explore the map](https://simondjanssen.nl/en/ai-map) · [How the score works](https://simondjanssen.nl/en/jpe) · [Method and sources](https://simondjanssen.nl/en/ai-map/methodology) · [Hugging Face](https://huggingface.co/datasets/simondjanssen/ai-impact-map) · [Skill on ClawHub](https://clawhub.ai/simondjanssen/skills/ai-impact-map)

> **Personal project.** Not affiliated with the author's employer. The scores and outlooks are estimates and can contain errors. Read the [disclaimer](#disclaimer).

## What is JPE?

JPE stands for Janssen Practical Exposure. It is a score from 0 to 10 that estimates how much of the work in an occupation AI can support or take over in practice. It also weighs what holds AI back at work, such as regulation, human contact, physical work and responsibility.

| Score | Rough reading |
|---|---|
| up to 3.5 | AI touches little of the work |
| above 3.5, below 6.5 | AI changes part of the work |
| 6.5 and higher | AI changes a lot of the work |

JPE is not the chance of losing a job, and it is not a percentage. The score is about the work. The outlook to 2030 is about the number of jobs. A job can score high and still grow.

## Use the API

```bash
curl "https://simondjanssen.nl/api/occupation?country=us&name=nurse"
```

| Request | Returns |
|---|---|
| `/api/occupation` | Countries and sources |
| `/api/occupation?country=de` | All occupations in a country |
| `/api/occupation?country=fr&name=infirmier` | One occupation, with tasks and related occupations |

Countries: `nl`, `us`, `uk`, `de`, `fr`. Job titles work in English and in the local language.

## Use the data

| File | Content |
|---|---|
| [`data/ai-impact-map.csv`](data/ai-impact-map.csv) | All 548 occupations with the same columns |
| [`data/countries/`](data/countries) | One file per country, with extra national columns |

```python
import csv

with open("data/ai-impact-map.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# Most exposed occupations in the UK
uk = [r for r in rows if r["country"] == "uk"]
for r in sorted(uk, key=lambda r: float(r["ai_score"]), reverse=True)[:5]:
    print(r["name"], r["ai_score"], f'{r["range_low"]}% to {r["range_high"]}%')
```

<details>
<summary>Columns in <code>ai-impact-map.csv</code></summary>

| Column | Meaning |
|---|---|
| `country` | Country code |
| `name`, `name_en` | Occupation in the local language and in English |
| `sector` | Sector, in the wording used for that country |
| `ai_score` | JPE score, 0 to 10 |
| `jobs` | People working in the occupation |
| `jobs_estimated` | `true` when it is not a direct official figure |
| `jobs_basis` | How the count was made: `official`, `cbs`, `cbs_sum` (two groups added), `cbs_minus` (group minus occupations shown separately), `register`, `share` (part of a wider group) or `own_estimate` |
| `in_totals` | `false` when the occupation shares a code with another one. Leave it out when adding up jobs |
| `salary` | Pay per year in `salary_currency`. Empty means no figure |
| `salary_basis` | `gross` or `net`. France is net |
| `salary_estimated` | `true` for the Netherlands: the author's own estimate, without a fixed formula |
| `salary_medians_averaged` | More than 1 means the figure is an average of that many group medians, not the median of the occupation |
| `salary_lower_bound` | `true` when the real figure is at least this amount |
| `forecast_2030_pct` | Middle of the outlook: expected change in jobs to 2030, in percent |
| `range_low`, `range_high` | Range of the outlook. Always quote this range |
| `trend` | The outlook in words |
| `notes` | Caveats for this occupation |
| `url` | Page about this occupation |

</details>

## Use it with an AI assistant

The skill in [`skills/ai-impact-map/SKILL.md`](skills/ai-impact-map/SKILL.md) tells an assistant how to call the API and how to read the answer. It is also on [ClawHub](https://clawhub.ai/simondjanssen/skills/ai-impact-map).

## Sources

| Country | Jobs | Base of the 2030 outlook |
|---|---|---|
| Netherlands | CBS, registers and own apportioning | ROA |
| United States | BLS Employment Projections | BLS Employment Projections 2025-35 |
| United Kingdom | ONS Annual Population Survey | DfE Working Futures |
| Germany | BIBB-IAB QuBe, Bundesagentur für Arbeit | BIBB-IAB QuBe |
| France | DARES | France Stratégie and DARES, Les métiers en 2030 |

An AI layer and a robotics layer come on top of the national projection, unless that projection already includes the effect.

## Limits

- The JPE scores are estimates made with language models. The 115 Dutch occupations were compared with the academic Felten AIOE index (r = 0.86).
- The outlook is a model with a range, not a promise.
- A score covers a whole occupation. One person's job can differ.
- The scores were set per country. Compare occupations within a country first.
- Do not compare salaries across countries directly. Currency and net or gross differ.
- Do not use this as the only reason for a decision about someone's job.

## Disclaimer

**This is a personal project.** It is not affiliated with, commissioned by or endorsed by the author's employer, and it does not represent the employer's views.

This data is provided as is, for information and research. It was compiled with care, but it can contain errors, outdated figures or wrong estimates. There is no guarantee that it is complete, correct or fit for your purpose.

- It is not career, financial, legal or HR advice.
- Check the official sources before you make a decision or publish a figure.
- Using the data, the API or the skill is at your own risk. To the extent permitted by law, the author is not liable for any damage that results from it.
- The API is free and comes without a guarantee of availability. It can change or stop.
- The statistical offices and institutes named as sources did not review or endorse these scores and outlooks.

Found a mistake? Please [open an issue](https://github.com/simondjanssen/ai-impact-map/issues), so it can be corrected.

## Update the data

```bash
python3 scripts/update.py
```

This rebuilds the `data` folder from the public API. It needs only Python 3.

## License and citation

The scores, outlooks and compilation are licensed under [CC BY 4.0](LICENSE). The official statistics remain subject to the terms of their publishers.

> Janssen, S. (2026). *AI Impact Map: AI exposure scores and jobs outlook to 2030 for 548 occupations in five countries* (Version 1.1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25626409

## Author

[Simon Janssen](https://simondjanssen.nl/en) is CTO and member of the executive management team at HappyNurse, Advisory Board member at CIONET Netherlands, keynote speaker and writer on AI, work and leadership.
