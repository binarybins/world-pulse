# r/collapse monthly review - 30 days to 2026-10-14

Write ONLY a JSON object matching the schema to:
`data/collapse/2026-10-14/analysis.json`
Then run: `python collapse_month.py --use-analysis`

## Instructions
You review the month's top r/collapse posts for a reader living in Singapore.

r/collapse is selected for doom, so it is a biased sensor: use it to find leads, never to
judge how bad the world is. The daily-brief excerpts below show what mainstream feeds and
indicators already covered this month.

For every post (refer to it by its number n):
- key: the theme it belongs to, or "other"
- kind: news | research | data | commentary | meme (image posts with no source are usually memes)
- sg_relevance 0-3: 0 none; 1 only via global markets or sentiment; 2 a plausible channel to
  Singapore within a year; 3 direct impact on Singapore. Singapore's exposures: imports over
  90% of its food and ~95% of electricity is imported gas; trade over 3x GDP; Strait of
  Malacca shipping and bunkering; transboundary haze; low-lying coast.
- in_daily_briefs: true only if the daily-brief excerpts covered the same development
- note: one line on what the linked source actually says, not the post's framing

theme_summary: which themes dominated once memes and commentary are excluded, and how that
compares with the daily brief's proximity scores.
leads: up to 5 developments from the posts that the daily briefs did NOT cover and that could
matter for Singapore - each with why.
bottom_line: 2-3 sentences - did the sub surface anything the daily briefs missed?

## JSON schema
```json
{
 "type": "object",
 "additionalProperties": false,
 "required": [
  "posts",
  "theme_summary",
  "leads",
  "bottom_line"
 ],
 "properties": {
  "posts": {
   "type": "array",
   "items": {
    "type": "object",
    "additionalProperties": false,
    "required": [
     "n",
     "key",
     "kind",
     "sg_relevance",
     "in_daily_briefs",
     "note"
    ],
    "properties": {
     "n": {
      "type": "integer"
     },
     "key": {
      "type": "string",
      "enum": [
       "war",
       "regional_flashpoint",
       "oil_energy",
       "food",
       "environment",
       "migration",
       "financial",
       "pandemic",
       "shipping",
       "other"
      ]
     },
     "kind": {
      "type": "string",
      "enum": [
       "news",
       "research",
       "data",
       "commentary",
       "meme"
      ]
     },
     "sg_relevance": {
      "type": "integer",
      "description": "0..3"
     },
     "in_daily_briefs": {
      "type": "boolean"
     },
     "note": {
      "type": "string"
     }
    }
   }
  },
  "theme_summary": {
   "type": "string"
  },
  "leads": {
   "type": "array",
   "items": {
    "type": "string"
   }
  },
  "bottom_line": {
   "type": "string"
  }
 }
}
```

## Top posts of the month
1. The Current Situation. (posted 2026-09-18, links to: i.redd.it)
2. Everything Seems Fine. (posted 2026-09-26, links to: i.redd.it)
3. Vegetables are now half as nutritious than 60 years ago. Experts have worked out why (posted 2026-10-10, links to: independent.co.uk)
4. The incoming ‘super’ El Niño is jaw-dropping and could mark one of the biggest global weather upheavals in a millennium, unleashing weather catastrophes around our world (posted 2026-09-16, links to: theguardian.com)
5. We will need a bigger chart soon - El Nino reaches 29.82 C avg on Sept 25 (posted 2026-09-27, links to: i.redd.it)
6. 'We're rapidly running out of time': 7 of Earth's 9 life support systems already breached, and the situation is getting worse, report warns (posted 2026-09-29, links to: livescience.com)
7. America is sliding into a dystopia – complete with TV executions (posted 2026-10-09, links to: independent.co.uk)
8. People dont realize how dependent most of the world is on oil and how quickly the economy/society will collapse without it (posted 2026-09-25, links to: reddit.com)
9. We will have a 1973/1981 recession very soon because of gas prices (posted 2026-09-19, links to: reddit.com)
10. All the Climate Canaries Are Dead! Professor Eliot Jacobson Says No Metaphor Can Capture How Fucked Everything Is (posted 2026-10-12, links to: substack.com)
11. We're gonna need a bigger chart (posted 2026-10-03, links to: i.redd.it)
12. We have a bigger chart (posted 2026-10-06, links to: i.redd.it)
13. Huge El Niño projected to cause 450,000 deaths in next six months (posted 2026-09-23, links to: theguardian.com)
14. Some gas stations "out of diesel" as prices surge (posted 2026-09-17, links to: newsweek.com)
15. The Massacres are Coming (posted 2026-10-02, links to: collapse2050.substack.com)
16. U.S. Military Prepares for Possible Action in Cuba (posted 2026-09-25, links to: newrepublic.com)
17. Russia: 189 people under observation after lab worker dies of possible pneumonic plague (posted 2026-10-03, links to: outbreaknewstoday.substack.com)
18. Saudis tell European refiners they’ll get no crude next month (posted 2026-09-18, links to: financialpost.com)
19. Concern mounts over slow-moving, planetary-scale ‘Kelvin’ wave heading for California | California (posted 2026-09-28, links to: theguardian.com)
20. 4 Billion Dead: ‘There Are No Words’ (posted 2026-09-15, links to: medialens.substack.com)
21. How record diesel prices will rip through the U.S. economy. Trucks, rails are only the start (posted 2026-09-20, links to: cnbc.com)
22. David Wallace-Wells in The New York Times: “We Aren’t Worrying Enough” — 4°C Climate Doomsday Is Still on the Table (posted 2026-09-24, links to: nytimes.com)
23. Incoming El Niño Is so Extreme It Doesn’t Have a Scientific Name (posted 2026-10-01, links to: insideclimatenews.org)
24. This Atlantic hurricane season is about to do something that hasn't happened in 175 years (posted 2026-09-15, links to: arstechnica.com)
25. "Save the Earth" (posted 2026-10-09, links to: i.redd.it)

## Daily-brief excerpts (1 days)
- 2026-10-14: Haze: hourly PM2.5 surges to 284 in the west; 24h PSI unhealthy across Singapore | Q3 GDP grows 5.4%, softer than Q2's four-year high but beating estimates | MAS holds monetary policy, lowers 2026 core inflation forecast | Petrol prices rise for a second straight day as Esso joins Caltex and Shell | MFA advises Singaporeans to defer travel to Saudi Arabia | Houthis strike Saudi Aramco after Saudi-led coalition hits Sanaa; more ship attacks in Hormuz | Philippines declares national energy emergency as Asia risks an energy crisis | DR Congo Ebola cases exceed 9,000 as containment falters | Ukraine: Zelensky decries lack of allied warning before Kyiv plant strike; Ukrainian drones hit 100km into Russia | IMF warns of a dangerous mix of AI boom and debt; US Treasury yields at a 24-year high | A-shares slide: ChiNext down 3.1%, more than 4,400 stocks fall (domestic hot lists) | Yibin stall owner drowns herself after a bad review and online abuse (Baidu, Zhihu) | Taiwan pressure campaign: TAO statements, PLA 'dagger gun' reveal; foreign press reports unprecedented drills across six maritime zones | Consumer weakness: China food prices fall for a 6th month; LV says Chinese demand fell 15% in Q3 (foreign coverage, Zhihu) | Three of the four northern Myanmar scam-compound crime families sentenced by China (Toutiao)
  proximity: environment p4, oil_energy p4, war p3, food p3, shipping p3, regional_flashpoint p2, financial p2, pandemic p2, migration p2
