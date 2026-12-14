# IAB Content Taxonomy 2.2 → 3.1: one map, three uses

**Version 1.2 (2026-12-03).** An independent research resource. It is not produced or endorsed by IAB Tech Lab.

If you have rules written in **IAB Content Taxonomy 2.2** (for example "block News and Politics", or "target Automotive"), this map says which **3.1** codes the rule should use after the upgrade. It gives a **different answer for each use**, because the cost of a mistake is different:

| Column | Use | Mistake that matters most |
|---|---|---|
| **TARGET** | Buying / targeting (pre-bid) | Paying for pages that are not on topic |
| **AVOID-PRE** | Brand-safety avoidance **before** the bid | Missing an unsafe page (a wrong block only costs reach) |
| **AVOID-POST** | Avoidance **after** the impression is bought | Blocking an impression already paid for |

**Human review.** Every learned addition was then checked by a human.

## Contents

- [How to read a row](#how-to-read-a-row)
- [Licence and attribution](#licence-and-attribution)
- [2.2 topic codes](#22-topic-codes)
  - [Automotive](#automotive)
  - [Books and Literature](#books-and-literature)
  - [Business and Finance](#business-and-finance)
  - [Careers](#careers)
  - [Education](#education)
  - [Events and Attractions](#events-and-attractions)
  - [Family and Relationships](#family-and-relationships)
  - [Fine Art](#fine-art)
  - [Food & Drink](#food--drink)
  - [Healthy Living](#healthy-living)
  - [Hobbies & Interests](#hobbies--interests)
  - [Home & Garden](#home--garden)
  - [Medical Health](#medical-health)
  - [Movies](#movies)
  - [Music and Audio](#music-and-audio)
  - [News and Politics](#news-and-politics)
  - [Personal Finance](#personal-finance)
  - [Pets](#pets)
  - [Pop Culture](#pop-culture)
  - [Real Estate](#real-estate)
  - [Religion & Spirituality](#religion--spirituality)
  - [Science](#science)
  - [Shopping](#shopping)
  - [Sports](#sports)
  - [Style & Fashion](#style--fashion)
  - [Technology & Computing](#technology--computing)
  - [Television](#television)
  - [Travel](#travel)
  - [Video Gaming](#video-gaming)
  - [Sensitive Topics](#sensitive-topics)
- [2.2 codes that are not topics](#22-codes-that-are-not-topics)
  - [Content Channel](#content-channel)
  - [Content Type](#content-type)
  - [Content Media Format](#content-media-format)
  - [Content Language](#content-language)
  - [Content Source](#content-source)
  - [Content Source Geo](#content-source-geo)
  - [Brand Suitability and Risk](#brand-suitability-and-risk)
- [3.1 codes that are not in 2.2](#31-codes-that-are-not-in-22)
  - [3.1 topics](#31-topics)
  - [3.0 vectors](#30-vectors)

## How to read a row
- **2.2** is the old code and its 2.2 name.
- **Change in 3.1** describes changes to the code, name, parent, or descendants. A retained ID and name can still have a change note if its place in the hierarchy or its descendants changed.
- **IAB MAPPER proposal** is what [iab-mapper](https://github.com/IABTechLab/iab-mapper) (IAB Tech Lab and Mixpeek) proposes for the code, run with its default settings. It matches the 2.2 label to 3.1 topic labels and returns up to three codes. "(no match)" means it proposed nothing. It maps topic codes only, so the codes that are not topics show "—". It gives one answer for every use, and it is shown for comparison only.
- **`[ParentN]`** after a code means the code has children in its own taxonomy (2.2, 3.1 or the 3.0 vectors). N is its tier: `[Parent1]` is a top-level code, `[Parent2]` a second-level code, and so on. Codes without the tag have no children.
- **`X*`** means code X **and all its 3.1 descendants**. A plain `X` means that exact code only.
- **(A [AND] B)** means the page must carry **both** codes. For example, a 2.2 movie genre becomes "(Movies **[AND]** Comedy)".
- **`except X`** means X is excluded from the codes above it.
- **`[v]`** marks a 3.0 Descriptive Vector code, not a 3.1 topic. This map uses them together with 3.1 topics. For example, `[v] News` is the Content Purpose "News" (code 1020).
- **"TARGET + …"** means: block everything in the TARGET column, including its AND clauses, plus the listed codes. TARGET's `except` does not apply to the AVOID columns.
- **"same as TARGET"** means no additions for that row.
- **Comment** lists codes that our page evidence suggested for the AVOID columns but that the map leaves out:
  - **One-to-one codes.** When 3.1 keeps the 2.2 code with the same name, all three columns use that code. Any additions our method learned for it are listed here instead.
  - **Weak evidence.** An addition marked **(weak)** was seen on fewer than 5 pages, and fewer than half of the mapping engines proposed it.
  You can add the listed codes to the AVOID columns if you want broader avoidance.
- **`= XX`** after a language or country extension is the ISO code to use: ISO 639-1 for languages, ISO 3166-1 alpha-3 for countries.

The map has three parts: the 2.2 topic codes, then the 2.2 codes that are not topics, then the 3.1 codes that have no 2.2 code with the same id.

## Licence and attribution
- The IAB Tech Lab Content Taxonomies are licensed under CC BY 3.0: <https://github.com/InteractiveAdvertisingBureau/Taxonomies>.
- Code ids and names in this map come from these files:
  - 2.2 codes: [Content Taxonomy 2.2.tsv](https://github.com/InteractiveAdvertisingBureau/Taxonomies/blob/develop/Content%20Taxonomies/Content%20Taxonomy%202.2.tsv)
  - 3.1 topic codes: [Content Taxonomy 3.1.tsv](https://github.com/InteractiveAdvertisingBureau/Taxonomies/blob/develop/Content%20Taxonomies/Content%20Taxonomy%203.1.tsv)
  - 3.0 vector codes (`[v]`): [Content Taxonomy 3.0 Descriptive Vectors.tsv](https://github.com/InteractiveAdvertisingBureau/Taxonomies/blob/develop/Content%20Taxonomies/Content%20Taxonomy%203.0%20Descriptive%20Vectors.tsv)
- ISO codes for languages and countries come from the [ISO 639-2 list of the Library of Congress](https://www.loc.gov/standards/iso639-2/ISO-639-2_utf-8.txt) (its alpha-2 column is ISO 639-1) and from [ISO-3166-Countries-with-Regional-Codes](https://github.com/lukes/ISO-3166-Countries-with-Regional-Codes).


# 2.2 topic codes

## Automotive

<details><summary>41 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 1[Parent1] Automotive |  | 1[Parent1] Automotive | 1[Parent1]* Automotive | same as TARGET | same as TARGET |  |
| 2[Parent2] Auto Body Styles |  | 2[Parent2] Auto Body Styles | 2[Parent2]* Auto Body Styles | same as TARGET | same as TARGET |  |
| 3 Commercial Trucks |  | 3 Commercial Trucks | 3 Commercial Trucks | same as TARGET | same as TARGET |  |
| 4 Sedan |  | 4 Sedan | 4 Sedan | same as TARGET | same as TARGET |  |
| 5 Station Wagon |  | 5 Station Wagon | 5 Station Wagon | same as TARGET | same as TARGET |  |
| 6 SUV |  | 6 SUV | 6 SUV | same as TARGET | same as TARGET |  |
| 7 Van |  | 7 Van | 7 Van | same as TARGET | same as TARGET |  |
| 8 Convertible |  | 8 Convertible | 8 Convertible | same as TARGET | same as TARGET |  |
| 9 Coupe |  | 9 Coupe | 9 Coupe | same as TARGET | same as TARGET |  |
| 10 Crossover |  | 10 Crossover | 10 Crossover | same as TARGET | same as TARGET |  |
| 11 Hatchback |  | 11 Hatchback | 11 Hatchback | same as TARGET | same as TARGET |  |
| 12 Microcar |  | 12 Microcar | 12 Microcar | same as TARGET | same as TARGET |  |
| 13 Minivan |  | 13 Minivan | 13 Minivan | same as TARGET | same as TARGET |  |
| 14 Off-Road Vehicles |  | 14 Off-Road Vehicles | 14 Off-Road Vehicles | same as TARGET | same as TARGET |  |
| 15 Pickup Trucks |  | 15 Pickup Trucks | 15 Pickup Trucks | same as TARGET | same as TARGET |  |
| 16[Parent2] Auto Type |  | 16[Parent2] Auto Type | 16[Parent2]* Auto Type | same as TARGET | same as TARGET |  |
| 17 Budget Cars |  | 17 Budget Cars | 17 Budget Cars | same as TARGET | same as TARGET |  |
| 18 Certified Pre-Owned Cars |  | 18 Certified Pre-Owned Cars | 18 Certified Pre-Owned Cars | same as TARGET | same as TARGET |  |
| 19 Classic Cars |  | 19 Classic Cars | 19 Classic Cars | same as TARGET | same as TARGET |  |
| 20 Concept Cars |  | 20 Concept Cars | 20 Concept Cars | same as TARGET | same as TARGET |  |
| 21 Driverless Cars |  | 21 Driverless Cars | 21 Driverless Cars | same as TARGET | same as TARGET |  |
| 22 Green Vehicles |  | 22 Green Vehicles | 22 Green Vehicles | same as TARGET | same as TARGET |  |
| 23 Luxury Cars |  | 23 Luxury Cars | 23 Luxury Cars | same as TARGET | same as TARGET |  |
| 24 Performance Cars |  | 24 Performance Cars | 24 Performance Cars | same as TARGET | same as TARGET |  |
| 25 Car Culture |  | 25 Car Culture | 25 Car Culture | same as TARGET | same as TARGET |  |
| 26 Dash Cam Videos |  | 26 Dash Cam Videos | 26 Dash Cam Videos | same as TARGET | same as TARGET |  |
| 27 Motorcycles |  | 27 Motorcycles | 27 Motorcycles | same as TARGET | same as TARGET |  |
| 28 Road-Side Assistance |  | 28 Road-Side Assistance | 28 Road-Side Assistance | same as TARGET | same as TARGET |  |
| 29 Scooters |  | 29 Scooters | 29 Scooters | same as TARGET | same as TARGET |  |
| 30 Auto Buying and Selling |  | 30 Auto Buying and Selling | 30 Auto Buying and Selling | same as TARGET | same as TARGET |  |
| 31 Auto Insurance |  | 31 Auto Insurance | 31 Auto Insurance | same as TARGET | same as TARGET |  |
| 32 Auto Parts |  | 32 Auto Parts | 32 Auto Parts | same as TARGET | same as TARGET |  |
| 33 Auto Recalls |  | 33 Auto Recalls | 33 Auto Recalls | same as TARGET | same as TARGET |  |
| 34 Auto Repair |  | 34 Auto Repair | 34 Auto Repair | same as TARGET | same as TARGET |  |
| 35 Auto Safety |  | 35 Auto Safety | 35 Auto Safety | same as TARGET | same as TARGET |  |
| 36 Auto Shows |  | 36 Auto Shows | 36 Auto Shows | same as TARGET | same as TARGET |  |
| 37[Parent2] Auto Technology |  | 37[Parent2] Auto Technology | 37[Parent2]* Auto Technology | same as TARGET | same as TARGET |  |
| 38 Auto Infotainment Technologies |  | 38 Auto Infotainment Technologies | 38 Auto Infotainment Technologies | same as TARGET | same as TARGET |  |
| 39 Auto Navigation Systems |  | 39 Auto Navigation Systems | 39 Auto Navigation Systems | same as TARGET | same as TARGET |  |
| 40 Auto Safety Technologies |  | 40 Auto Safety Technologies | 40 Auto Safety Technologies | same as TARGET | same as TARGET |  |
| 41 Auto Rentals |  | 41 Auto Rentals | 41 Auto Rentals | same as TARGET | same as TARGET |  |

</details>

## Books and Literature

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 42[Parent1] Books and Literature | Lost five descendants. Biographies (44) and Young Adult Literature (51) moved to Genres. Children's Literature (45), Cookbooks (47), and Travel Books (50) were removed. | 42[Parent1] Books and Literature | 42[Parent1]* Books and Literature | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 44 Biographies. |
| 43 Art and Photography Books | Renamed 'Art and Photography'; still under Books and Literature. | 43 Art and Photography | 43 Art and Photography | same as TARGET | same as TARGET |  |
| 44 Biographies | Same ID is now the medium-independent genre Genres > Biographies; old meaning = biographies as books. | 44 Biographies | (<br>42[Parent1] Books and Literature **[AND]**<br>44 Biographies<br>) | same as TARGET | same as TARGET |  |
| 45 Children's Literature | Removed. Children's literature = Books and Literature AND Genres > Family/Children. | (no match) | (<br>42[Parent1] Books and Literature **[AND]**<br>645 Family/Children<br>) | same as TARGET | same as TARGET |  |
| 46 Comics and Graphic Novels |  | 46 Comics and Graphic Novels | 46 Comics and Graphic Novels | same as TARGET | same as TARGET |  |
| 47 Cookbooks | Removed. Cookbooks = Books and Literature AND Cooking (216). | (no match) | (<br>42[Parent1] Books and Literature **[AND]**<br>216 Cooking<br>) | same as TARGET | same as TARGET |  |
| 48 Fiction |  | 48 Fiction | 48 Fiction | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 42[Parent1] Books and Literature. |
| 49 Poetry |  | 49 Poetry | 49 Poetry | same as TARGET | same as TARGET |  |
| 50 Travel Books | Removed. Travel books = Books and Literature AND Travel. | (no match) | (<br>42[Parent1] Books and Literature **[AND]**<br>653[Parent1] Travel<br>) | same as TARGET | same as TARGET |  |
| 51 Young Adult Literature | Same ID is now Genres > Young Adult (any medium). | (no match) | (<br>42[Parent1] Books and Literature **[AND]**<br>51 Young Adult<br>) | same as TARGET | same as TARGET |  |

## Business and Finance

<details><summary>71 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 52[Parent1] Business and Finance |  | 52[Parent1] Business and Finance | 52[Parent1]* Business and Finance | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 597 Artificial Intelligence; 380 Crime; 278 Home Appliances (weak); 383 Law; 324 Movies; mm3UXx Online Piracy; 388 Political Issues & Policy. For AVOID-POST: 597 Artificial Intelligence; 278 Home Appliances (weak); mm3UXx Online Piracy. (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 53[Parent2] Business |  | 53[Parent2] Business | 53[Parent2]* Business | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 278 Home Appliances (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 54 Business Accounting & Finance |  | 54 Business Accounting & Finance | 54 Business Accounting & Finance | same as TARGET | same as TARGET |  |
| 55 Human Resources |  | 55 Human Resources | 55 Human Resources | same as TARGET | same as TARGET |  |
| 56 Large Business |  | 56 Large Business | 56 Large Business | same as TARGET | same as TARGET |  |
| 57 Logistics |  | 57 Logistics | 57 Logistics | same as TARGET | same as TARGET |  |
| 58 Marketing and Advertising |  | 58 Marketing and Advertising | 58 Marketing and Advertising | same as TARGET | same as TARGET |  |
| 59 Sales |  | 59 Sales | 59 Sales | same as TARGET | same as TARGET |  |
| 60 Small and Medium-sized Business |  | 60 Small and Medium-sized Business | 60 Small and Medium-sized Business | same as TARGET | same as TARGET |  |
| 61 Startups |  | 61 Startups | 61 Startups | same as TARGET | same as TARGET |  |
| 62 Business Administration |  | 62 Business Administration | 62 Business Administration | same as TARGET | same as TARGET |  |
| 63[Parent3] Business Banking & Finance |  | 63[Parent3] Business Banking & Finance | 63[Parent3]* Business Banking & Finance | same as TARGET | same as TARGET |  |
| 64 Angel Investment |  | 64 Angel Investment | 64 Angel Investment | same as TARGET | same as TARGET |  |
| 65 Bankruptcy |  | 65 Bankruptcy | 65 Bankruptcy | same as TARGET | same as TARGET |  |
| 66 Business Loans |  | 66 Business Loans | 66 Business Loans | same as TARGET | same as TARGET |  |
| 67 Debt Factoring & Invoice Discounting |  | 67 Debt Factoring & Invoice Discounting | 67 Debt Factoring & Invoice Discounting | same as TARGET | same as TARGET |  |
| 68 Mergers and Acquisitions |  | 68 Mergers and Acquisitions | 68 Mergers and Acquisitions | same as TARGET | same as TARGET |  |
| 69 Private Equity |  | 69 Private Equity | 69 Private Equity | same as TARGET | same as TARGET |  |
| 70 Sale & Lease Back |  | 70 Sale & Lease Back | 70 Sale & Lease Back | same as TARGET | same as TARGET |  |
| 71 Venture Capital |  | 71 Venture Capital | 71 Venture Capital | same as TARGET | same as TARGET |  |
| 72 Business I.T. |  | 72 Business I.T. | 72 Business I.T. | same as TARGET | same as TARGET |  |
| 73 Business Operations |  | 73 Business Operations | 73 Business Operations | same as TARGET | same as TARGET |  |
| 74[Parent3] Consumer Issues |  | 74[Parent3] Consumer Issues | 74[Parent3]* Consumer Issues | same as TARGET | same as TARGET |  |
| 75 Recalls |  | 75 Recalls | 75 Recalls | same as TARGET | same as TARGET |  |
| 76 Executive Leadership & Management |  | 76 Executive Leadership & Management | 76 Executive Leadership & Management | same as TARGET | same as TARGET |  |
| 77 Government Business |  | 77 Government Business | 77 Government Business | same as TARGET | same as TARGET |  |
| 78 Green Solutions |  | 78 Green Solutions | 78 Green Solutions | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 278 Home Appliances (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 79 Business Utilities |  | 79 Business Utilities | 79 Business Utilities | same as TARGET | same as TARGET |  |
| 80[Parent2] Economy |  | 80[Parent2] Economy | 80[Parent2]* Economy | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 114 Retail Industry (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 81 Commodities |  | 81 Commodities | 81 Commodities | same as TARGET | same as TARGET |  |
| 82 Currencies |  | 82 Currencies | 82 Currencies | same as TARGET | same as TARGET |  |
| 83 Financial Crisis |  | 83 Financial Crisis | 83 Financial Crisis | same as TARGET | same as TARGET |  |
| 84 Financial Reform |  | 84 Financial Reform | 84 Financial Reform | same as TARGET | same as TARGET |  |
| 85 Financial Regulation |  | 85 Financial Regulation | 85 Financial Regulation | same as TARGET | same as TARGET |  |
| 86 Gasoline Prices |  | 86 Gasoline Prices | 86 Gasoline Prices | same as TARGET | same as TARGET |  |
| 87 Housing Market |  | 87 Housing Market | 87 Housing Market | same as TARGET | same as TARGET |  |
| 88 Interest Rates |  | 88 Interest Rates | 88 Interest Rates | same as TARGET | same as TARGET |  |
| 89 Job Market |  | 89 Job Market | 89 Job Market | same as TARGET | same as TARGET |  |
| 90[Parent2] Industries |  | 90[Parent2] Industries | 90[Parent2]* Industries | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 597 Artificial Intelligence; 324 Movies; mm3UXx Online Piracy. For AVOID-POST: 597 Artificial Intelligence; mm3UXx Online Piracy. |
| 91 Advertising Industry |  | 91 Advertising Industry | 91 Advertising Industry | same as TARGET | same as TARGET |  |
| 92 Education industry |  | 92 Education industry | 92 Education industry | same as TARGET | same as TARGET |  |
| 93 Entertainment Industry |  | 93 Entertainment Industry | 93 Entertainment Industry | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 324 Movies. |
| 94 Environmental Services Industry |  | 94 Environmental Services Industry | 94 Environmental Services Industry | same as TARGET | same as TARGET |  |
| 95 Financial Industry |  | 95 Financial Industry | 95 Financial Industry | same as TARGET | same as TARGET |  |
| 96 Food Industry |  | 96 Food Industry | 96 Food Industry | same as TARGET | same as TARGET |  |
| 97 Healthcare Industry |  | 97 Healthcare Industry | 97 Healthcare Industry | same as TARGET | same as TARGET |  |
| 98 Hospitality Industry |  | 98 Hospitality Industry | 98 Hospitality Industry | same as TARGET | same as TARGET |  |
| 99 Information Services Industry |  | 99 Information Services Industry | 99 Information Services Industry | same as TARGET | same as TARGET |  |
| 100 Legal Services Industry |  | 100 Legal Services Industry | 100 Legal Services Industry | same as TARGET | same as TARGET |  |
| 101 Logistics and Transportation Industry |  | 101 Logistics and Transportation Industry | 101 Logistics and Transportation Industry | same as TARGET | same as TARGET |  |
| 102 Agriculture |  | 102 Agriculture | 102 Agriculture | same as TARGET | same as TARGET |  |
| 103 Management Consulting Industry |  | 103 Management Consulting Industry | 103 Management Consulting Industry | same as TARGET | same as TARGET |  |
| 104 Manufacturing Industry |  | 104 Manufacturing Industry | 104 Manufacturing Industry | same as TARGET | same as TARGET |  |
| 105 Mechanical and Industrial Engineering Industry |  | 105 Mechanical and Industrial Engineering Industry | 105 Mechanical and Industrial Engineering Industry | same as TARGET | same as TARGET |  |
| 106 Media Industry |  | 106 Media Industry | 106 Media Industry | same as TARGET | same as TARGET |  |
| 107 Metals Industry |  | 107 Metals Industry | 107 Metals Industry | same as TARGET | same as TARGET |  |
| 108 Non-Profit Organizations |  | 108 Non-Profit Organizations | 108 Non-Profit Organizations | same as TARGET | same as TARGET |  |
| 109 Pharmaceutical Industry |  | 109 Pharmaceutical Industry | 109 Pharmaceutical Industry | same as TARGET | same as TARGET |  |
| 110 Power and Energy Industry |  | 110 Power and Energy Industry | 110 Power and Energy Industry | same as TARGET | same as TARGET |  |
| 111 Publishing Industry |  | 111 Publishing Industry | 111 Publishing Industry | same as TARGET | same as TARGET |  |
| 112 Real Estate Industry |  | 112 Real Estate Industry | 112 Real Estate Industry | same as TARGET | same as TARGET |  |
| 113 Apparel Industry |  | 113 Apparel Industry | 113 Apparel Industry | same as TARGET | same as TARGET |  |
| 114 Retail Industry |  | 114 Retail Industry | 114 Retail Industry | same as TARGET | same as TARGET |  |
| 115 Technology Industry |  | 115 Technology Industry | 115 Technology Industry | same as TARGET | same as TARGET |  |
| 116 Telecommunications Industry |  | 116 Telecommunications Industry | 116 Telecommunications Industry | same as TARGET | same as TARGET |  |
| 117 Automotive Industry |  | 117 Automotive Industry | 117 Automotive Industry | same as TARGET | same as TARGET |  |
| 118 Aviation Industry |  | 118 Aviation Industry | 118 Aviation Industry | same as TARGET | same as TARGET |  |
| 119 Biotech and Biomedical Industry |  | 119 Biotech and Biomedical Industry | 119 Biotech and Biomedical Industry | same as TARGET | same as TARGET |  |
| 120 Civil Engineering Industry |  | 120 Civil Engineering Industry | 120 Civil Engineering Industry | same as TARGET | same as TARGET |  |
| 121 Construction Industry |  | 121 Construction Industry | 121 Construction Industry | same as TARGET | same as TARGET |  |
| 122 Defense Industry |  | 122 Defense Industry | 122 Defense Industry | same as TARGET | same as TARGET |  |

</details>

## Careers

<details><summary>9 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 123[Parent1] Careers |  | 123[Parent1] Careers | 123[Parent1]* Careers | same as TARGET | same as TARGET |  |
| 124 Apprenticeships |  | 124 Apprenticeships | 124 Apprenticeships | same as TARGET | same as TARGET |  |
| 125 Career Advice |  | 125 Career Advice | 125 Career Advice | same as TARGET | same as TARGET |  |
| 126 Career Planning |  | 126 Career Planning | 126 Career Planning | same as TARGET | same as TARGET |  |
| 127[Parent2] Job Search |  | 127[Parent2] Job Search | 127[Parent2]* Job Search | same as TARGET | same as TARGET |  |
| 128 Job Fairs |  | 128 Job Fairs | 128 Job Fairs | same as TARGET | same as TARGET |  |
| 129 Resume Writing and Advice |  | 129 Resume Writing and Advice | 129 Resume Writing and Advice | same as TARGET | same as TARGET |  |
| 130 Remote Working |  | 130 Remote Working | 130 Remote Working | same as TARGET | same as TARGET |  |
| 131 Vocational Training |  | 131 Vocational Training | 131 Vocational Training | same as TARGET | same as TARGET |  |

</details>

## Education

<details><summary>18 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 132[Parent1] Education |  | 132[Parent1] Education | 132[Parent1]* Education | same as TARGET | same as TARGET |  |
| 133 Adult Education |  | 133 Adult Education | 133 Adult Education | same as TARGET | same as TARGET |  |
| 134 Private School |  | 134 Private School | 134 Private School | same as TARGET | same as TARGET |  |
| 135 Secondary Education |  | 135 Secondary Education | 135 Secondary Education | same as TARGET | same as TARGET |  |
| 136 Special Education |  | 136 Special Education | 136 Special Education | same as TARGET | same as TARGET |  |
| 137[Parent2] College Education |  | 137[Parent2] College Education | 137[Parent2]* College Education | same as TARGET | same as TARGET |  |
| 138 College Planning |  | 138 College Planning | 138 College Planning | same as TARGET | same as TARGET |  |
| 139[Parent3] Postgraduate Education |  | 139[Parent3] Postgraduate Education | 139[Parent3]* Postgraduate Education | same as TARGET | same as TARGET |  |
| 140 Professional School |  | 140 Professional School | 140 Professional School | same as TARGET | same as TARGET |  |
| 141 Undergraduate Education |  | 141 Undergraduate Education | 141 Undergraduate Education | same as TARGET | same as TARGET |  |
| 142 Early Childhood Education |  | 142 Early Childhood Education | 142 Early Childhood Education | same as TARGET | same as TARGET |  |
| 143[Parent2] Educational Assessment |  | 143[Parent2] Educational Assessment | 143[Parent2]* Educational Assessment | same as TARGET | same as TARGET |  |
| 144 Standardized Testing |  | 144 Standardized Testing | 144 Standardized Testing | same as TARGET | same as TARGET |  |
| 145 Homeschooling |  | 145 Homeschooling | 145 Homeschooling | same as TARGET | same as TARGET |  |
| 146 Homework and Study |  | 146 Homework and Study | 146 Homework and Study | same as TARGET | same as TARGET |  |
| 147 Language Learning |  | 147 Language Learning | 147 Language Learning | same as TARGET | same as TARGET |  |
| 148 Online Education |  | 148 Online Education | 148 Online Education | same as TARGET | same as TARGET |  |
| 149 Primary Education |  | 149 Primary Education | 149 Primary Education | same as TARGET | same as TARGET |  |

</details>

## Events and Attractions

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 150[Parent1] Events and Attractions | Renamed 'Attractions'. Event types moved to Events (8VZQHL), National & Civic Holidays (157) moved under Holidays, Party Supplies and Decorations (161) moved under Shopping, and Personal Celebrations & Life Events (163) became a top-level topic. | (no match) | 150[Parent1]* Attractions;<br>157 National & Civic Holidays;<br>161 Party Supplies and Decorations;<br>163[Parent1]* Personal Celebrations & Life Events;<br>8VZQHL[Parent1]* Events;<br>524 Poker and Professional Gambling | TARGET +<br>201[Parent1]* Fine Art;<br>338[Parent2]* Music | TARGET +<br>201[Parent1]* Fine Art;<br>338[Parent2]* Music | Added on page evidence (Claude and Codex labels): 524 Poker and Professional Gambling (all columns); 201 Fine Art and 338 Music (AVOID columns).<br>Left out in human review: 349 Contemporary Hits/Pop/Top 40; 355 Hip Hop Music; 1KXCLD[Parent1] Holidays; 207 Modern Art; 324 Movies; 156 Musical. |
| 151 Amusement and Theme Parks |  | 151 Amusement and Theme Parks | 151 Amusement and Theme Parks | same as TARGET | same as TARGET |  |
| 152 Fashion Events | Removed. Fashion events = Events AND Style & Fashion. | (no match) | (<br>8VZQHL[Parent1] Events **[AND]**<br>552[Parent1] Style & Fashion<br>) | same as TARGET | same as TARGET |  |
| 153 Historic Site and Landmark Tours |  | 153 Historic Site and Landmark Tours | 153 Historic Site and Landmark Tours | same as TARGET | same as TARGET |  |
| 154 Malls & Shopping Centers |  | 154 Malls & Shopping Centers | 154 Malls & Shopping Centers | same as TARGET | same as TARGET |  |
| 155 Museums & Galleries |  | 155 Museums & Galleries | 155 Museums & Galleries | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 201[Parent1] Fine Art; 207 Modern Art. |
| 156 Musicals | Same ID is now Genres > Musical (any medium). Stage musicals = Musical AND Theater Venues, or Musical AND Events. | 156 Musical | (<br>156 Musical **[AND]**<br>177 Theater Venues<br>);<br>(<br>156 Musical **[AND]**<br>8VZQHL[Parent1] Events<br>) | same as TARGET | same as TARGET |  |
| 157 National & Civic Holidays | Moved from Events and Attractions to Holidays (1KXCLD). | 157 National & Civic Holidays | 157 National & Civic Holidays | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 1KXCLD[Parent1] Holidays. |
| 158 Nightclubs |  | 158 Nightclubs | 158 Nightclubs | same as TARGET | same as TARGET |  |
| 159 Outdoor Activities |  | 159 Outdoor Activities | 159 Outdoor Activities | same as TARGET | same as TARGET |  |
| 160 Parks & Nature |  | 160 Parks & Nature | 160 Parks & Nature | same as TARGET | same as TARGET |  |
| 161 Party Supplies and Decorations | Moved under Shopping. | 161 Party Supplies and Decorations | 161 Party Supplies and Decorations | same as TARGET | same as TARGET |  |
| 162 Awards Shows | Moved from Events and Attractions to Events (8VZQHL). | 162 Awards Shows | 162 Awards Shows | same as TARGET | same as TARGET |  |
| 163[Parent2] Personal Celebrations & Life Events | Became a top-level topic. It was under Events and Attractions. | 163[Parent1] Personal Celebrations & Life Events | 163[Parent1]* Personal Celebrations & Life Events | same as TARGET | same as TARGET |  |
| 164 Anniversary |  | 164 Anniversary | 164 Anniversary | same as TARGET | same as TARGET |  |
| 165 Wedding |  | 165 Wedding | 165 Wedding | same as TARGET | same as TARGET |  |
| 166 Baby Shower |  | 166 Baby Shower | 166 Baby Shower | same as TARGET | same as TARGET |  |
| 167 Bachelor Party |  | 167 Bachelor Party | 167 Bachelor Party | same as TARGET | same as TARGET |  |
| 168 Bachelorette Party |  | 168 Bachelorette Party | 168 Bachelorette Party | same as TARGET | same as TARGET |  |
| 169 Birth |  | 169 Birth | 169 Birth | same as TARGET | same as TARGET |  |
| 170 Birthday |  | 170 Birthday | 170 Birthday | same as TARGET | same as TARGET |  |
| 171 Funeral |  | 171 Funeral | 171 Funeral | same as TARGET | same as TARGET |  |
| 172 Graduation |  | 172 Graduation | 172 Graduation | same as TARGET | same as TARGET |  |
| 173 Prom |  | 173 Prom | 173 Prom | same as TARGET | same as TARGET |  |
| 174 Political Event | Removed, no successor. Political events = Events AND Politics. | (no match) | (<br>8VZQHL[Parent1] Events **[AND]**<br>386[Parent1] Politics<br>) | same as TARGET | same as TARGET |  |
| 175 Religious Events | Removed, no successor. Religious events = Events AND Religion & Spirituality. | (no match) | (<br>8VZQHL[Parent1] Events **[AND]**<br>453[Parent1] Religion & Spirituality<br>) | same as TARGET | same as TARGET |  |
| 176 Sporting Events | Removed. Sporting events = Events AND Sports; live coverage may also carry the Event form-factor vectors (Y2MK22 video, MJDJZY audio). | (no match) | (<br>8VZQHL[Parent1] Events **[AND]**<br>483[Parent1] Sports<br>) | same as TARGET | same as TARGET |  |
| 177 Theater Venues and Events | Renamed 'Theater Venues' under Attractions; theater events have no code in 3.1 (no theater genre). | (no match) | 177 Theater Venues | same as TARGET | same as TARGET |  |
| 178 Zoos & Aquariums |  | 178 Zoos & Aquariums | 178 Zoos & Aquariums | same as TARGET | same as TARGET |  |
| 179 Bars & Restaurants |  | 179 Bars & Restaurants | 179 Bars & Restaurants | same as TARGET | same as TARGET |  |
| 180 Business Expos & Conferences | Moved from Events and Attractions to Events (8VZQHL). | 180 Business Expos & Conferences | 180 Business Expos & Conferences | same as TARGET | same as TARGET |  |
| 181 Casinos & Gambling |  | 181 Casinos & Gambling | 181 Casinos & Gambling;<br>524 Poker and Professional Gambling | same as TARGET | same as TARGET | Added on page evidence (Claude and Codex labels): 524 Poker and Professional Gambling (all columns).<br>New in 3.1, also relevant for AVOID-PRE: ZJG29S Casino and Gambling Video Games. |
| 182 Cinemas and Events | Removed. Film events = Events AND Movies; cinema venues themselves have no 3.1 code. | (no match) | (<br>8VZQHL[Parent1] Events **[AND]**<br>324 Movies<br>) | same as TARGET | same as TARGET |  |
| 183 Comedy Events | Removed. Comedy events = Events AND Genres > Comedy. | (no match) | (<br>8VZQHL[Parent1] Events **[AND]**<br>646 Comedy<br>) | same as TARGET | same as TARGET |  |
| 184 Concerts & Music Events | Removed. Concerts = Events AND Music; live coverage may carry the Event form-factor vectors. | (no match) | (<br>8VZQHL[Parent1] Events **[AND]**<br>338[Parent2] Music<br>) | TARGET +<br>338[Parent2]* Music | TARGET +<br>338[Parent2]* Music | Added on page evidence (Claude and Codex labels): 338 Music (AVOID columns).<br>Left out on weak evidence, for AVOID-PRE and AVOID-POST: 349 Contemporary Hits/Pop/Top 40 (weak); 363[Parent3] Rock Music (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines.<br>Left out in human review: 355 Hip Hop Music. |
| 185 Fan Conventions | Moved from Events and Attractions to Events (8VZQHL). | 185 Fan Conventions | 185 Fan Conventions | same as TARGET | same as TARGET |  |

## Family and Relationships

<details><summary>15 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 186[Parent1] Family and Relationships |  | 186[Parent1] Family and Relationships | 186[Parent1]* Family and Relationships | same as TARGET | same as TARGET |  |
| 187 Bereavement |  | 187 Bereavement | 187 Bereavement | same as TARGET | same as TARGET |  |
| 188 Dating |  | 188 Dating | 188 Dating | same as TARGET | same as TARGET |  |
| 189 Divorce |  | 189 Divorce | 189 Divorce | same as TARGET | same as TARGET |  |
| 190 Eldercare |  | 190 Eldercare | 190 Eldercare | same as TARGET | same as TARGET |  |
| 191 Marriage and Civil Unions |  | 191 Marriage and Civil Unions | 191 Marriage and Civil Unions | same as TARGET | same as TARGET |  |
| 192[Parent2] Parenting |  | 192[Parent2] Parenting | 192[Parent2]* Parenting | same as TARGET | same as TARGET |  |
| 193 Adoption and Fostering |  | 193 Adoption and Fostering | 193 Adoption and Fostering | same as TARGET | same as TARGET |  |
| 194 Daycare and Pre-School |  | 194 Daycare and Pre-School | 194 Daycare and Pre-School | same as TARGET | same as TARGET |  |
| 195 Internet Safety |  | 195 Internet Safety | 195 Internet Safety | same as TARGET | same as TARGET |  |
| 196 Parenting Babies and Toddlers |  | 196 Parenting Babies and Toddlers | 196 Parenting Babies and Toddlers | same as TARGET | same as TARGET |  |
| 197 Parenting Children Aged 4-11 |  | 197 Parenting Children Aged 4-11 | 197 Parenting Children Aged 4-11 | same as TARGET | same as TARGET |  |
| 198 Parenting Teens |  | 198 Parenting Teens | 198 Parenting Teens | same as TARGET | same as TARGET |  |
| 199 Special Needs Kids |  | 199 Special Needs Kids | 199 Special Needs Kids | same as TARGET | same as TARGET |  |
| 200 Single Life |  | 200 Single Life | 200 Single Life | same as TARGET | same as TARGET |  |

</details>

## Fine Art

<details><summary>9 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 201[Parent1] Fine Art |  | 201[Parent1] Fine Art | 201[Parent1]* Fine Art | same as TARGET | same as TARGET |  |
| 202 Costume |  | 202 Costume | 202 Costume | same as TARGET | same as TARGET |  |
| 203 Dance |  | 203 Dance | 203 Dance | same as TARGET | same as TARGET |  |
| 204 Design |  | 204 Design | 204 Design | same as TARGET | same as TARGET |  |
| 205 Digital Arts |  | 205 Digital Arts | 205 Digital Arts | same as TARGET | same as TARGET |  |
| 206 Fine Art Photography |  | 206 Fine Art Photography | 206 Fine Art Photography | same as TARGET | same as TARGET |  |
| 207 Modern Art |  | 207 Modern Art | 207 Modern Art | same as TARGET | same as TARGET |  |
| 208 Opera |  | 208 Opera | 208 Opera | same as TARGET | same as TARGET |  |
| 209 Theater |  | 209 Theater | 209 Theater | same as TARGET | same as TARGET |  |

</details>

## Food & Drink

<details><summary>13 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 210[Parent1] Food & Drink |  | 210[Parent1] Food & Drink | 210[Parent1]* Food & Drink | same as TARGET | same as TARGET |  |
| 211 Alcoholic Beverages |  | 211 Alcoholic Beverages | 211 Alcoholic Beverages | same as TARGET | same as TARGET |  |
| 212 Vegan Diets |  | 212 Vegan Diets | 212 Vegan Diets | same as TARGET | same as TARGET |  |
| 213 Vegetarian Diets |  | 213 Vegetarian Diets | 213 Vegetarian Diets | same as TARGET | same as TARGET |  |
| 214 World Cuisines |  | 214 World Cuisines | 214 World Cuisines | same as TARGET | same as TARGET |  |
| 215 Barbecues and Grilling |  | 215 Barbecues and Grilling | 215 Barbecues and Grilling | same as TARGET | same as TARGET |  |
| 216 Cooking |  | 216 Cooking | 216 Cooking | same as TARGET | same as TARGET |  |
| 217 Desserts and Baking |  | 217 Desserts and Baking | 217 Desserts and Baking | same as TARGET | same as TARGET |  |
| 218 Dining Out |  | 218 Dining Out | 218 Dining Out | same as TARGET | same as TARGET |  |
| 219 Food Allergies |  | 219 Food Allergies | 219 Food Allergies | same as TARGET | same as TARGET |  |
| 220 Food Movements |  | 220 Food Movements | 220 Food Movements | same as TARGET | same as TARGET |  |
| 221 Healthy Cooking and Eating |  | 221 Healthy Cooking and Eating | 221 Healthy Cooking and Eating | same as TARGET | same as TARGET |  |
| 222 Non-Alcoholic Beverages |  | 222 Non-Alcoholic Beverages | 222 Non-Alcoholic Beverages | same as TARGET | same as TARGET |  |

</details>

## Healthy Living

<details><summary>16 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 223[Parent1] Healthy Living |  | 223[Parent1] Healthy Living | 223[Parent1]* Healthy Living | same as TARGET | same as TARGET |  |
| 224 Children's Health |  | 224 Children's Health | 224 Children's Health | same as TARGET | same as TARGET |  |
| 225[Parent2] Fitness and Exercise |  | 225[Parent2] Fitness and Exercise | 225[Parent2]* Fitness and Exercise | same as TARGET | same as TARGET |  |
| 226 Participant Sports |  | 226 Participant Sports | 226 Participant Sports | same as TARGET | same as TARGET |  |
| 227 Running and Jogging |  | 227 Running and Jogging | 227 Running and Jogging | same as TARGET | same as TARGET |  |
| 228 Men's Health |  | 228 Men's Health | 228 Men's Health | same as TARGET | same as TARGET |  |
| 229 Nutrition |  | 229 Nutrition | 229 Nutrition | same as TARGET | same as TARGET |  |
| 230 Senior Health |  | 230 Senior Health | 230 Senior Health | same as TARGET | same as TARGET |  |
| 231 Weight Loss |  | 231 Weight Loss | 231 Weight Loss | same as TARGET | same as TARGET |  |
| 232[Parent2] Wellness |  | 232[Parent2] Wellness | 232[Parent2]* Wellness | same as TARGET | same as TARGET |  |
| 233[Parent3] Alternative Medicine |  | 233[Parent3] Alternative Medicine | 233[Parent3]* Alternative Medicine | same as TARGET | same as TARGET |  |
| 234 Herbs and Supplements |  | 234 Herbs and Supplements | 234 Herbs and Supplements | same as TARGET | same as TARGET |  |
| 235 Holistic Health |  | 235 Holistic Health | 235 Holistic Health | same as TARGET | same as TARGET |  |
| 236 Physical Therapy |  | 236 Physical Therapy | 236 Physical Therapy | same as TARGET | same as TARGET |  |
| 237 Smoking Cessation |  | 237 Smoking Cessation | 237 Smoking Cessation | same as TARGET | same as TARGET |  |
| 238 Women's Health |  | 238 Women's Health | 238 Women's Health | same as TARGET | same as TARGET |  |

</details>

## Hobbies & Interests

<details><summary>35 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 239[Parent1] Hobbies & Interests |  | 239[Parent1] Hobbies & Interests | 239[Parent1]* Hobbies & Interests | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 335 Fantasy (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 240 Antiquing and Antiques |  | 240 Antiquing and Antiques | 240 Antiquing and Antiques | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: EZWB7V History (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 241 Magic and Illusion |  | 241 Magic and Illusion | 241 Magic and Illusion | same as TARGET | same as TARGET |  |
| 242 Model Toys |  | 242 Model Toys | 242 Model Toys | same as TARGET | same as TARGET |  |
| 243 Musical Instruments |  | 243 Musical Instruments | 243 Musical Instruments | same as TARGET | same as TARGET |  |
| 244 Paranormal Phenomena |  | 244 Paranormal Phenomena | 244 Paranormal Phenomena | same as TARGET | same as TARGET |  |
| 245 Radio Control |  | 245 Radio Control | 245 Radio Control | same as TARGET | same as TARGET |  |
| 246 Sci-fi and Fantasy |  | 246 Sci-fi and Fantasy | 246 Sci-fi and Fantasy | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 335 Fantasy (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 247 Workshops and Classes |  | 247 Workshops and Classes | 247 Workshops and Classes | same as TARGET | same as TARGET |  |
| 248[Parent2] Arts and Crafts |  | 248[Parent2] Arts and Crafts | 248[Parent2]* Arts and Crafts | same as TARGET | same as TARGET |  |
| 249 Beadwork |  | 249 Beadwork | 249 Beadwork | same as TARGET | same as TARGET |  |
| 250 Candle and Soap Making |  | 250 Candle and Soap Making | 250 Candle and Soap Making | same as TARGET | same as TARGET |  |
| 251 Drawing and Sketching |  | 251 Drawing and Sketching | 251 Drawing and Sketching | same as TARGET | same as TARGET |  |
| 252 Jewelry Making |  | 252 Jewelry Making | 252 Jewelry Making | same as TARGET | same as TARGET |  |
| 253 Needlework |  | 253 Needlework | 253 Needlework | same as TARGET | same as TARGET |  |
| 254 Painting |  | 254 Painting | 254 Painting | same as TARGET | same as TARGET |  |
| 255 Photography |  | 255 Photography | 255 Photography | same as TARGET | same as TARGET |  |
| 256 Scrapbooking |  | 256 Scrapbooking | 256 Scrapbooking | same as TARGET | same as TARGET |  |
| 257 Woodworking |  | 257 Woodworking | 257 Woodworking | same as TARGET | same as TARGET |  |
| 258 Beekeeping |  | 258 Beekeeping | 258 Beekeeping | same as TARGET | same as TARGET |  |
| 259 Birdwatching |  | 259 Birdwatching | 259 Birdwatching | same as TARGET | same as TARGET |  |
| 260 Cigars |  | 260 Cigars | 260 Cigars | same as TARGET | same as TARGET |  |
| 261[Parent2] Collecting |  | 261[Parent2] Collecting | 261[Parent2]* Collecting | same as TARGET | same as TARGET |  |
| 262 Comic Books |  | 262 Comic Books | 262 Comic Books | same as TARGET | same as TARGET |  |
| 263 Stamps and Coins |  | 263 Stamps and Coins | 263 Stamps and Coins | same as TARGET | same as TARGET |  |
| 264[Parent2] Content Production |  | 264[Parent2] Content Production | 264[Parent2]* Content Production | same as TARGET | same as TARGET |  |
| 265 Audio Production |  | 265 Audio Production | 265 Audio Production | same as TARGET | same as TARGET |  |
| 266 Freelance Writing |  | 266 Freelance Writing | 266 Freelance Writing | same as TARGET | same as TARGET |  |
| 267 Screenwriting |  | 267 Screenwriting | 267 Screenwriting | same as TARGET | same as TARGET |  |
| 268 Video Production |  | 268 Video Production | 268 Video Production | same as TARGET | same as TARGET |  |
| 269[Parent2] Games and Puzzles |  | 269[Parent2] Games and Puzzles; 270 Board Games and Puzzles | 269[Parent2]* Games and Puzzles | same as TARGET | same as TARGET |  |
| 270 Board Games and Puzzles |  | 270 Board Games and Puzzles; 269[Parent2] Games and Puzzles | 270 Board Games and Puzzles | same as TARGET | same as TARGET |  |
| 271 Card Games |  | 271 Card Games | 271 Card Games | same as TARGET | same as TARGET |  |
| 272 Roleplaying Games |  | 272 Roleplaying Games | 272 Roleplaying Games | same as TARGET | same as TARGET |  |
| 273 Genealogy and Ancestry |  | 273 Genealogy and Ancestry | 273 Genealogy and Ancestry | same as TARGET | same as TARGET |  |

</details>

## Home & Garden

<details><summary>12 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 274[Parent1] Home & Garden |  | 274[Parent1] Home & Garden | 274[Parent1]* Home & Garden | same as TARGET | same as TARGET |  |
| 275 Gardening |  | 275 Gardening | 275 Gardening | same as TARGET | same as TARGET |  |
| 276 Remodeling & Construction |  | 276 Remodeling & Construction | 276 Remodeling & Construction | same as TARGET | same as TARGET |  |
| 277 Smart Home |  | 277 Smart Home | 277 Smart Home | same as TARGET | same as TARGET |  |
| 278 Home Appliances |  | 278 Home Appliances | 278 Home Appliances | same as TARGET | same as TARGET |  |
| 279 Home Entertaining |  | 279 Home Entertaining | 279 Home Entertaining | same as TARGET | same as TARGET |  |
| 280 Home Improvement |  | 280 Home Improvement | 280 Home Improvement | same as TARGET | same as TARGET |  |
| 281 Home Security |  | 281 Home Security | 281 Home Security | same as TARGET | same as TARGET |  |
| 282 Indoor Environmental Quality |  | 282 Indoor Environmental Quality | 282 Indoor Environmental Quality | same as TARGET | same as TARGET |  |
| 283 Interior Decorating |  | 283 Interior Decorating | 283 Interior Decorating | same as TARGET | same as TARGET |  |
| 284 Landscaping |  | 284 Landscaping | 284 Landscaping | same as TARGET | same as TARGET |  |
| 285 Outdoor Decorating |  | 285 Outdoor Decorating | 285 Outdoor Decorating | same as TARGET | same as TARGET |  |

</details>

## Medical Health

<details><summary>38 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 286[Parent1] Medical Health |  | 286[Parent1] Medical Health | 286[Parent1]* Medical Health | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 232[Parent2] Wellness. |
| 287[Parent2] Diseases and Conditions |  | 287[Parent2] Diseases and Conditions | 287[Parent2]* Diseases and Conditions | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 232[Parent2] Wellness. |
| 288 Allergies |  | 288 Allergies | 288 Allergies | same as TARGET | same as TARGET |  |
| 289 Ear, Nose and Throat Conditions |  | 289 Ear, Nose and Throat Conditions | 289 Ear, Nose and Throat Conditions | same as TARGET | same as TARGET |  |
| 290[Parent3] Endocrine and Metabolic Diseases |  | 290[Parent3] Endocrine and Metabolic Diseases | 290[Parent3]* Endocrine and Metabolic Diseases | same as TARGET | same as TARGET |  |
| 291 Hormonal Disorders |  | 291 Hormonal Disorders | 291 Hormonal Disorders | same as TARGET | same as TARGET |  |
| 292 Menopause |  | 292 Menopause | 292 Menopause | same as TARGET | same as TARGET |  |
| 293 Thyroid Disorders |  | 293 Thyroid Disorders | 293 Thyroid Disorders | same as TARGET | same as TARGET |  |
| 294 Eye and Vision Conditions |  | 294 Eye and Vision Conditions | 294 Eye and Vision Conditions | same as TARGET | same as TARGET |  |
| 295 Foot Health |  | 295 Foot Health | 295 Foot Health | same as TARGET | same as TARGET |  |
| 296 Heart and Cardiovascular Diseases |  | 296 Heart and Cardiovascular Diseases | 296 Heart and Cardiovascular Diseases | same as TARGET | same as TARGET |  |
| 297 Infectious Diseases |  | 297 Infectious Diseases | 297 Infectious Diseases | same as TARGET | same as TARGET |  |
| 298[Parent3] Injuries |  | 298[Parent3] Injuries | 298[Parent3]* Injuries | same as TARGET | same as TARGET |  |
| 299 First Aid |  | 299 First Aid | 299 First Aid | same as TARGET | same as TARGET |  |
| 300 Lung and Respiratory Health |  | 300 Lung and Respiratory Health | 300 Lung and Respiratory Health | same as TARGET | same as TARGET |  |
| 301 Mental Health |  | 301 Mental Health; 316 Dental Health | 301 Mental Health | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 232[Parent2] Wellness (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 302[Parent3] Reproductive Health |  | 302[Parent3] Reproductive Health | 302[Parent3]* Reproductive Health | same as TARGET | same as TARGET |  |
| 303 Birth Control |  | 303 Birth Control | 303 Birth Control | same as TARGET | same as TARGET |  |
| 304 Infertility |  | 304 Infertility | 304 Infertility | same as TARGET | same as TARGET |  |
| 305 Pregnancy |  | 305 Pregnancy | 305 Pregnancy | same as TARGET | same as TARGET |  |
| 306 Blood Disorders |  | 306 Blood Disorders | 306 Blood Disorders | same as TARGET | same as TARGET |  |
| 307[Parent3] Sexual Health |  | 307[Parent3] Sexual Health | 307[Parent3]* Sexual Health | same as TARGET | same as TARGET |  |
| 308 Sexual Conditions |  | 308 Sexual Conditions | 308 Sexual Conditions | same as TARGET | same as TARGET |  |
| 309 Skin and Dermatology |  | 309 Skin and Dermatology | 309 Skin and Dermatology | same as TARGET | same as TARGET |  |
| 310 Sleep Disorders |  | 310 Sleep Disorders | 310 Sleep Disorders | same as TARGET | same as TARGET |  |
| 311 Substance Abuse |  | 311 Substance Abuse | 311 Substance Abuse | same as TARGET | same as TARGET |  |
| 312 Bone and Joint Conditions |  | 312 Bone and Joint Conditions | 312 Bone and Joint Conditions | same as TARGET | same as TARGET |  |
| 313 Brain and Nervous System Disorders |  | 313 Brain and Nervous System Disorders | 313 Brain and Nervous System Disorders | same as TARGET | same as TARGET |  |
| 314 Cancer |  | 314 Cancer | 314 Cancer | same as TARGET | same as TARGET |  |
| 315 Cold and Flu |  | 315 Cold and Flu | 315 Cold and Flu | same as TARGET | same as TARGET |  |
| 316 Dental Health |  | 316 Dental Health; 301 Mental Health | 316 Dental Health | same as TARGET | same as TARGET |  |
| 317 Diabetes |  | 317 Diabetes | 317 Diabetes | same as TARGET | same as TARGET |  |
| 318 Digestive Disorders |  | 318 Digestive Disorders | 318 Digestive Disorders | same as TARGET | same as TARGET |  |
| 319 Medical Tests |  | 319 Medical Tests | 319 Medical Tests | same as TARGET | same as TARGET |  |
| 320 Pharmaceutical Drugs |  | 320 Pharmaceutical Drugs | 320 Pharmaceutical Drugs | same as TARGET | same as TARGET |  |
| 321 Surgery |  | 321 Surgery | 321 Surgery | same as TARGET | same as TARGET |  |
| 322 Vaccines |  | 322 Vaccines | 322 Vaccines | same as TARGET | same as TARGET |  |
| 323 Cosmetic Medical Services |  | 323 Cosmetic Medical Services | 323 Cosmetic Medical Services | same as TARGET | same as TARGET |  |

</details>

## Movies

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 324[Parent1] Movies | Moved under Entertainment. 324 now marks content ABOUT film; the film itself is the Movie form factor (20L2OV), so both are needed. | 324 Movies | 20L2OV [v] Movie;<br>324 Movies | same as TARGET | same as TARGET | Left out in human review: 325 Action/Adventure; 332 Documentary; 652 Science Fiction. |
| 325 Action and Adventure Movies | Same ID is now Genres > Action/Adventure (any medium). Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>325 Action/Adventure<br>);<br>(<br>324 Movies **[AND]**<br>325 Action/Adventure<br>) | same as TARGET | same as TARGET |  |
| 326 Romance Movies | Same ID is now Genres > Romance (any medium). Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>326 Romance<br>);<br>(<br>324 Movies **[AND]**<br>326 Romance<br>) | same as TARGET | same as TARGET |  |
| 327 Science Fiction Movies | Removed. = Movies AND Genres > Science Fiction. Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | 652 Science Fiction | (<br>20L2OV [v] Movie **[AND]**<br>652 Science Fiction<br>);<br>(<br>324 Movies **[AND]**<br>652 Science Fiction<br>) | same as TARGET | same as TARGET |  |
| 328 Special Interest Movies | Removed. = Movie AND Special Interest (Indie/Art House). Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>643 Special Interest (Indie/Art House)<br>);<br>(<br>324 Movies **[AND]**<br>643 Special Interest (Indie/Art House)<br>) | same as TARGET | same as TARGET |  |
| 329 Animation Movies | Removed. = Movies AND Genres > Animation & Anime. Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>641 Animation & Anime<br>);<br>(<br>324 Movies **[AND]**<br>641 Animation & Anime<br>) | same as TARGET | same as TARGET |  |
| 330 Comedy Movies | Removed. = Movies AND Genres > Comedy. Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>646 Comedy<br>);<br>(<br>324 Movies **[AND]**<br>646 Comedy<br>) | same as TARGET | same as TARGET |  |
| 331 Crime and Mystery Movies | Same ID is now Genres > Mystery: wider in medium, narrower in scope. Crime films about real crimes = the new genre True Crime (KHPC5A); crime thrillers fall under the new genre Thriller (700), which is wider than crime. Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>331 Mystery<br>);<br>(<br>324 Movies **[AND]**<br>331 Mystery<br>);<br>(<br>20L2OV [v] Movie **[AND]**<br>KHPC5A True Crime<br>);<br>(<br>324 Movies **[AND]**<br>KHPC5A True Crime<br>) | same as TARGET | same as TARGET | New in 3.1, left out because it is wider than crime: 700 Thriller. |
| 332 Documentary Movies | Same ID is now Genres > Documentary. Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>332 Documentary<br>);<br>(<br>324 Movies **[AND]**<br>332 Documentary<br>) | same as TARGET | same as TARGET |  |
| 333 Drama Movies | Removed. = Movies AND Genres > Drama. Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>647 Drama<br>);<br>(<br>324 Movies **[AND]**<br>647 Drama<br>) | same as TARGET | same as TARGET |  |
| 334 Family and Children Movies | Removed. = Movies AND Genres > Family/Children. Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>645 Family/Children<br>);<br>(<br>324 Movies **[AND]**<br>645 Family/Children<br>) | same as TARGET | same as TARGET |  |
| 335 Fantasy Movies | Same ID is now Genres > Fantasy. Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>335 Fantasy<br>);<br>(<br>324 Movies **[AND]**<br>335 Fantasy<br>) | same as TARGET | same as TARGET |  |
| 336 Horror Movies | Same ID is now Genres > Horror. Film itself = Movie form factor (20L2OV) AND genre; articles about such films = Movies (324) AND genre (3.x implementation guidance). | (no match) | (<br>20L2OV [v] Movie **[AND]**<br>336 Horror<br>);<br>(<br>324 Movies **[AND]**<br>336 Horror<br>) | same as TARGET | same as TARGET |  |
| 337 World Movies | Removed. No 'world/international' genre in 3.1; nearest is Movies (much broader). | (no match) | (none) | 20L2OV [v] Movie;<br>324 Movies | 20L2OV [v] Movie;<br>324 Movies | Left out on weak evidence, for AVOID-PRE and AVOID-POST: 162 Awards Shows (weak); 647 Drama (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |

## Music and Audio

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 338[Parent1] Music and Audio | Renamed 'Music' under Entertainment; radio genres moved to Genres. Generic audio content is now the Audio form-factor vector (1023). | (no match) | 338[Parent2]* Music;<br>370 Sports Radio;<br>371 Talk Radio;<br>376 Public Radio;<br>(<br>7OCXIZ [v] Radio **[AND]**<br>1013 [v] Educational Content<br>);<br>(<br>7OCXIZ [v] Radio **[AND]**<br>1020 [v] News<br>);<br>(<br>7OCXIZ [v] Radio **[AND]**<br>1020 [v] News **[AND]**<br>52[Parent1] Business and Finance<br>) | same as TARGET | same as TARGET |  |
| 339[Parent2] Adult Contemporary Music |  | 339[Parent3] Adult Contemporary Music | 339[Parent3]* Adult Contemporary Music | same as TARGET | same as TARGET |  |
| 340 Soft AC Music |  | 340 Soft AC Music | 340 Soft AC Music | same as TARGET | same as TARGET |  |
| 341 Urban AC Music |  | 341 Urban AC Music | 341 Urban AC Music | same as TARGET | same as TARGET |  |
| 342 Adult Album Alternative |  | 342 Adult Album Alternative | 342 Adult Album Alternative | same as TARGET | same as TARGET |  |
| 343 Alternative Music |  | 343 Alternative Music | 343 Alternative Music | TARGET +<br>338[Parent2]* Music | same as TARGET | One-to-one code: TARGET and AVOID-POST keep it. Added on page evidence (Claude and Codex labels): 338 Music (AVOID-PRE). Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 365 Alternative Rock (weak). For AVOID-POST: 338[Parent2] Music. (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 344 Children's Music |  | 344 Children's Music | 344 Children's Music | same as TARGET | same as TARGET |  |
| 345 Classic Hits |  | 345 Classic Hits | 345 Classic Hits | same as TARGET | same as TARGET |  |
| 346 Classical Music |  | 346 Classical Music | 346 Classical Music | same as TARGET | same as TARGET |  |
| 347 College Radio |  | 347 College Radio | 347 College Radio | same as TARGET | same as TARGET |  |
| 348 Comedy (Music and Audio) |  | 348 Comedy (Music and Audio) | 348 Comedy (Music and Audio) | same as TARGET | same as TARGET |  |
| 349 Contemporary Hits/Pop/Top 40 |  | 349 Contemporary Hits/Pop/Top 40 | 349 Contemporary Hits/Pop/Top 40 | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 338[Parent2] Music. |
| 350 Country Music |  | 350 Country Music | 350 Country Music | same as TARGET | same as TARGET |  |
| 351 Dance and Electronic Music |  | 351 Dance and Electronic Music | 351 Dance and Electronic Music | same as TARGET | same as TARGET |  |
| 352 World/International Music |  | 352 World/International Music | 352 World/International Music | same as TARGET | same as TARGET |  |
| 353 Songwriters/Folk |  | 353 Songwriters/Folk | 353 Songwriters/Folk | same as TARGET | same as TARGET |  |
| 354 Gospel Music |  | 354 Gospel Music | 354 Gospel Music | same as TARGET | same as TARGET |  |
| 355 Hip Hop Music |  | 355 Hip Hop Music | 355 Hip Hop Music | same as TARGET | same as TARGET |  |
| 356 Inspirational/New Age Music |  | 356 Inspirational/New Age Music | 356 Inspirational/New Age Music | same as TARGET | same as TARGET |  |
| 357 Jazz |  | 357 Jazz | 357 Jazz | same as TARGET | same as TARGET |  |
| 358 Oldies/Adult Standards |  | 358 Oldies/Adult Standards | 358 Oldies/Adult Standards | same as TARGET | same as TARGET |  |
| 359 Reggae |  | 359 Reggae | 359 Reggae | same as TARGET | same as TARGET |  |
| 360 Blues |  | 360 Blues | 360 Blues | same as TARGET | same as TARGET |  |
| 361 Religious (Music and Audio) |  | 361 Religious (Music and Audio) | 361 Religious (Music and Audio) | same as TARGET | same as TARGET |  |
| 362 R&B/Soul/Funk |  | 362 R&B/Soul/Funk | 362 R&B/Soul/Funk | same as TARGET | same as TARGET |  |
| 363[Parent2] Rock Music |  | 363[Parent3] Rock Music | 363[Parent3]* Rock Music | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 343 Alternative Music (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 364 Album-oriented Rock |  | 364 Album-oriented Rock | 364 Album-oriented Rock | same as TARGET | same as TARGET |  |
| 365 Alternative Rock |  | 365 Alternative Rock | 365 Alternative Rock | same as TARGET | same as TARGET |  |
| 366 Classic Rock |  | 366 Classic Rock | 366 Classic Rock | same as TARGET | same as TARGET |  |
| 367 Hard Rock |  | 367 Hard Rock | 367 Hard Rock | same as TARGET | same as TARGET |  |
| 368 Soft Rock |  | 368 Soft Rock | 368 Soft Rock | same as TARGET | same as TARGET |  |
| 369 Soundtracks, TV and Showtunes |  | 369 Soundtracks, TV and Showtunes | 369 Soundtracks, TV and Showtunes | same as TARGET | same as TARGET |  |
| 370 Sports Radio | Moved from Music and Audio to Genres (SPSHQ5). | 370 Sports Radio | 370 Sports Radio | same as TARGET | same as TARGET |  |
| 371[Parent2] Talk Radio | Moved to Genres > Talk Radio; its children were removed. | 371 Talk Radio | 371 Talk Radio;<br>376 Public Radio;<br>(<br>7OCXIZ [v] Radio **[AND]**<br>1013 [v] Educational Content<br>);<br>(<br>7OCXIZ [v] Radio **[AND]**<br>1020 [v] News<br>);<br>(<br>7OCXIZ [v] Radio **[AND]**<br>1020 [v] News **[AND]**<br>52[Parent1] Business and Finance<br>) | same as TARGET | same as TARGET |  |
| 372 Business News Radio | Removed. = Radio form factor AND News AND Business and Finance. | (no match) | (<br>7OCXIZ [v] Radio **[AND]**<br>1020 [v] News **[AND]**<br>52[Parent1] Business and Finance<br>) | same as TARGET | same as TARGET |  |
| 373 Educational Radio | Removed. = Radio form factor AND Educational purpose (1013). | (no match) | (<br>7OCXIZ [v] Radio **[AND]**<br>1013 [v] Educational Content<br>) | same as TARGET | same as TARGET |  |
| 374 News Radio | Removed. = Radio form factor AND News (1020). | (no match) | (<br>7OCXIZ [v] Radio **[AND]**<br>1020 [v] News<br>) | same as TARGET | same as TARGET |  |
| 375 News/Talk Radio | Removed. = news radio of any format (Radio AND News) or news-focused talk (Talk Radio AND News). | (no match) | (<br>371 Talk Radio **[AND]**<br>1020 [v] News<br>);<br>(<br>7OCXIZ [v] Radio **[AND]**<br>1020 [v] News<br>) | same as TARGET | same as TARGET |  |
| 376 Public Radio | Moved from Talk Radio to Genres (SPSHQ5). | 376 Public Radio | 376 Public Radio | same as TARGET | same as TARGET |  |
| 377 Urban Contemporary Music |  | 377 Urban Contemporary Music | 377 Urban Contemporary Music | same as TARGET | same as TARGET |  |
| 378 Variety (Music and Audio) |  | 378 Variety (Music and Audio) | 378 Variety (Music and Audio) | same as TARGET | same as TARGET |  |

## News and Politics

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 379[Parent1] News and Politics | Removed (dissolved). Children became Tier-1 roots. 'News' as such exists only as the vectors News (1020) and Opinion & Op-Ed (BEZLLC), which mark news on any subject (1020 was already the 2.2 Content Type 'News'), so they are used in AVOID-PRE only. | (no match) | 380 Crime;<br>383 Law;<br>386[Parent1]* Politics;<br>389 War and Conflicts;<br>390 Weather | TARGET +<br>1020 [v] News;<br>BEZLLC [v] Opinion & Op-Ed;<br>381 Disasters | TARGET +<br>381 Disasters;<br>I4GWl6 Death, Injury, or Military Conflict;<br>618 Information and Network Security;<br>XtODT3 Crime & Harmful Acts to Individuals, Society & Human Right Violations | Added on page evidence (Claude and Codex labels): 380 Crime and 389 War and Conflicts (all columns); 381 Disasters, I4GWl6, 618 and XtODT3 (AVOID-POST).<br>Left out in human review: Z7rJBM Debated Sensitive Social Issues; 122 Defense Industry; 297 Infectious Diseases; 8FD8nI Terrorism; HxqYV1 Hate Speech and Acts of Aggression; avbNf2 Arms & Ammunition; pg0WhF Illegal Drugs, Tobacco, eCigarettes, Vaping, Alcohol. |
| 380 Crime | Became a top-level topic. It was under News and Politics. | 380 Crime | 380 Crime | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: XtODT3 Crime & Harmful Acts to Individuals, Society & Human Right Violations.<br>New in 3.1, also relevant for AVOID-PRE: KHPC5A True Crime. |
| 381 Disasters | Became a top-level topic. It was under News and Politics. | 381 Disasters | 381 Disasters | same as TARGET | same as TARGET |  |
| 382 International News | Removed. The only proxies are the vectors News (1020) and Opinion & Op-Ed (BEZLLC), which mark news on any subject; they are not used, because they cost more than they catch even pre-bid. AVOID-PRE uses the hard-news topics and does not distinguish international news from other news. | (no match) | (none) | 380 Crime;<br>381 Disasters;<br>383 Law;<br>386[Parent1]* Politics;<br>389 War and Conflicts;<br>390 Weather | 387 Elections;<br>389 War and Conflicts | Added on page evidence (Claude and Codex labels): 387 Elections; 389 War and Conflicts (AVOID-POST).<br>Removed on page evidence (Claude and Codex labels): 1020 [v] News; BEZLLC [v] Opinion & Op-Ed.<br>Left out on weak evidence, for AVOID-PRE and AVOID-POST: 80[Parent2] Economy (weak); 8FD8nI Terrorism (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines.<br>Left out in human review: 110 Power and Energy Industry; 122 Defense Industry; 297 Infectious Diseases; 618 Information and Network Security; XtODT3 Crime & Harmful Acts to Individuals, Society & Human Right Violations; pg0WhF Illegal Drugs, Tobacco, eCigarettes, Vaping, Alcohol. |
| 383 Law | Became a top-level topic. It was under News and Politics. | 383 Law | 383 Law | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 380 Crime. |
| 384 Local News | Removed. The only proxies are the vectors News (1020) and Opinion & Op-Ed (BEZLLC), which mark news on any subject; they are not used, because they cost more than they catch even pre-bid. AVOID-PRE uses the hard-news topics and does not distinguish local news from other news. | (no match) | (none) | 380 Crime;<br>381 Disasters;<br>383 Law;<br>389 War and Conflicts;<br>390 Weather | (none) | Removed on page evidence (Claude and Codex labels): 1020 [v] News; BEZLLC [v] Opinion & Op-Ed; 386[Parent1]* Politics.<br>Left out on weak evidence, for AVOID-PRE and AVOID-POST: 122 Defense Industry (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 385 National News | Removed. The only proxies are the vectors News (1020) and Opinion & Op-Ed (BEZLLC), which mark news on any subject; they are not used, because they cost more than they catch even pre-bid. AVOID-PRE uses the hard-news topics and does not distinguish national news from other news. | (no match) | (none) | 380 Crime;<br>381 Disasters;<br>383 Law;<br>389 War and Conflicts;<br>390 Weather | (none) | Removed on page evidence (Claude and Codex labels): 1020 [v] News; BEZLLC [v] Opinion & Op-Ed; 386[Parent1]* Politics.<br>Left out on weak evidence, for AVOID-PRE and AVOID-POST: 394 Government Support and Welfare (weak); 311 Substance Abuse (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines.<br>Left out in human review: Z7rJBM Debated Sensitive Social Issues. |
| 386[Parent2] Politics | Promoted to Tier 1. Lost child War and Conflicts (389, now Tier 1); gained Civic affairs (8YPBBL), carved out of the old meaning. | 386[Parent1] Politics | 386[Parent1]* Politics;<br>389 War and Conflicts | same as TARGET | same as TARGET | Added on page evidence (Claude and Codex labels): 389 War and Conflicts (all columns), which was a 2.2 child of Politics.<br>Left out in human review: Z7rJBM Debated Sensitive Social Issues; 383 Law. |
| 387 Elections |  | 387 Elections | 387 Elections | same as TARGET | same as TARGET |  |
| 388 Political Issues | Renamed 'Political Issues & Policy'. | (no match) | (<br>388 Political Issues & Policy **[AND]**<br>Z7rJBM Debated Sensitive Social Issues<br>);<br>(<br>388 Political Issues & Policy **[AND]**<br>89 Job Market<br>);<br>(<br>388 Political Issues & Policy **[AND]**<br>HxqYV1 Hate Speech and Acts of Aggression<br>) | 388 Political Issues & Policy | 388 Political Issues & Policy | Narrowed on page evidence (Claude and Codex labels): TARGET keeps 388 Political Issues & Policy only together with Z7rJBM, 89 or HxqYV1, because 3.1's 388 also tags everyday political news; the AVOID columns keep 388 on its own.<br>Left out in human review: 8YPBBL Civic affairs; Z7rJBM Debated Sensitive Social Issues; HxqYV1 Hate Speech and Acts of Aggression; 89 Job Market. |
| 389 War and Conflicts | Became a top-level topic. It was under Politics. | 389 War and Conflicts | 389 War and Conflicts | same as TARGET | same as TARGET |  |
| 390 Weather | Moved under Science. | 390 Weather | 390 Weather | same as TARGET | same as TARGET |  |

## Personal Finance

<details><summary>31 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 391[Parent1] Personal Finance |  | 391[Parent1] Personal Finance | 391[Parent1]* Personal Finance | same as TARGET | same as TARGET |  |
| 392 Consumer Banking |  | 392 Consumer Banking | 392 Consumer Banking | same as TARGET | same as TARGET |  |
| 393[Parent2] Financial Assistance |  | 393[Parent2] Financial Assistance | 393[Parent2]* Financial Assistance | same as TARGET | same as TARGET |  |
| 394 Government Support and Welfare |  | 394 Government Support and Welfare | 394 Government Support and Welfare | same as TARGET | same as TARGET |  |
| 395 Student Financial Aid |  | 395 Student Financial Aid | 395 Student Financial Aid | same as TARGET | same as TARGET |  |
| 396 Financial Planning |  | 396 Financial Planning | 396 Financial Planning | same as TARGET | same as TARGET |  |
| 397 Frugal Living |  | 397 Frugal Living | 397 Frugal Living | same as TARGET | same as TARGET |  |
| 398[Parent2] Insurance |  | 398[Parent2] Insurance; 403 Pet Insurance | 398[Parent2]* Insurance | same as TARGET | same as TARGET |  |
| 399 Health Insurance |  | 399 Health Insurance | 399 Health Insurance | same as TARGET | same as TARGET |  |
| 400 Home Insurance |  | 400 Home Insurance | 400 Home Insurance | same as TARGET | same as TARGET |  |
| 401 Life Insurance |  | 401 Life Insurance | 401 Life Insurance | same as TARGET | same as TARGET |  |
| 402 Motor Insurance |  | 402 Motor Insurance | 402 Motor Insurance | same as TARGET | same as TARGET |  |
| 403 Pet Insurance |  | 403 Pet Insurance; 398[Parent2] Insurance | 403 Pet Insurance | same as TARGET | same as TARGET |  |
| 404 Travel Insurance |  | 404 Travel Insurance | 404 Travel Insurance | same as TARGET | same as TARGET |  |
| 405[Parent2] Personal Debt |  | 405[Parent2] Personal Debt | 405[Parent2]* Personal Debt | same as TARGET | same as TARGET |  |
| 406 Credit Cards |  | 406 Credit Cards | 406 Credit Cards | same as TARGET | same as TARGET |  |
| 407 Home Financing |  | 407 Home Financing | 407 Home Financing | same as TARGET | same as TARGET |  |
| 408 Personal Loans |  | 408 Personal Loans | 408 Personal Loans | same as TARGET | same as TARGET |  |
| 409 Student Loans |  | 409 Student Loans | 409 Student Loans | same as TARGET | same as TARGET |  |
| 410[Parent2] Personal Investing |  | 410[Parent2] Personal Investing | 410[Parent2]* Personal Investing | same as TARGET | same as TARGET |  |
| 411 Hedge Funds |  | 411 Hedge Funds | 411 Hedge Funds | same as TARGET | same as TARGET |  |
| 412 Mutual Funds |  | 412 Mutual Funds | 412 Mutual Funds | same as TARGET | same as TARGET |  |
| 413 Options |  | 413 Options | 413 Options | same as TARGET | same as TARGET |  |
| 414 Stocks and Bonds |  | 414 Stocks and Bonds | 414 Stocks and Bonds | same as TARGET | same as TARGET |  |
| 415 Personal Taxes |  | 415 Personal Taxes | 415 Personal Taxes | same as TARGET | same as TARGET |  |
| 416 Retirement Planning |  | 416 Retirement Planning | 416 Retirement Planning | same as TARGET | same as TARGET |  |
| 417[Parent2] Home Utilities |  | 417[Parent2] Home Utilities | 417[Parent2]* Home Utilities | same as TARGET | same as TARGET |  |
| 418 Gas and Electric |  | 418 Gas and Electric | 418 Gas and Electric | same as TARGET | same as TARGET |  |
| 419 Internet Service Providers |  | 419 Internet Service Providers | 419 Internet Service Providers | same as TARGET | same as TARGET |  |
| 420 Phone Services |  | 420 Phone Services | 420 Phone Services | same as TARGET | same as TARGET |  |
| 421 Water Services |  | 421 Water Services | 421 Water Services | same as TARGET | same as TARGET |  |

</details>

## Pets

<details><summary>10 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 422[Parent1] Pets |  | 422[Parent1] Pets | 422[Parent1]* Pets | same as TARGET | same as TARGET |  |
| 423 Birds |  | 423 Birds | 423 Birds | same as TARGET | same as TARGET |  |
| 424 Cats |  | 424 Cats | 424 Cats | same as TARGET | same as TARGET |  |
| 425 Dogs |  | 425 Dogs | 425 Dogs | same as TARGET | same as TARGET |  |
| 426 Fish and Aquariums |  | 426 Fish and Aquariums | 426 Fish and Aquariums | same as TARGET | same as TARGET |  |
| 427 Large Animals |  | 427 Large Animals | 427 Large Animals | same as TARGET | same as TARGET |  |
| 428 Pet Adoptions |  | 428 Pet Adoptions | 428 Pet Adoptions | same as TARGET | same as TARGET |  |
| 429 Reptiles |  | 429 Reptiles | 429 Reptiles | same as TARGET | same as TARGET |  |
| 430 Veterinary Medicine |  | 430 Veterinary Medicine | 430 Veterinary Medicine | same as TARGET | same as TARGET |  |
| 431 Pet Supplies |  | 431 Pet Supplies | 431 Pet Supplies | same as TARGET | same as TARGET |  |

</details>

## Pop Culture

<details><summary>9 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 432[Parent1] Pop Culture |  | 432[Parent1] Pop Culture | 432[Parent1]* Pop Culture | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 1014 [v] Entertainment Content. |
| 433 Celebrity Deaths |  | 433 Celebrity Deaths | 433 Celebrity Deaths | same as TARGET | same as TARGET |  |
| 434 Celebrity Families |  | 434 Celebrity Families | 434 Celebrity Families | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 432[Parent1] Pop Culture (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 435 Celebrity Homes |  | 435 Celebrity Homes | 435 Celebrity Homes | same as TARGET | same as TARGET |  |
| 436 Celebrity Pregnancy |  | 436 Celebrity Pregnancy | 436 Celebrity Pregnancy | same as TARGET | same as TARGET |  |
| 437 Celebrity Relationships |  | 437 Celebrity Relationships | 437 Celebrity Relationships | same as TARGET | same as TARGET |  |
| 438 Celebrity Scandal |  | 438 Celebrity Scandal | 438 Celebrity Scandal | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 432[Parent1] Pop Culture (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 439 Celebrity Style |  | 439 Celebrity Style | 439 Celebrity Style | same as TARGET | same as TARGET |  |
| 440 Humor and Satire |  | 440 Humor and Satire | 440 Humor and Satire | same as TARGET | same as TARGET |  |

</details>

## Real Estate

<details><summary>12 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 441[Parent1] Real Estate |  | 441[Parent1] Real Estate | 441[Parent1]* Real Estate | same as TARGET | same as TARGET |  |
| 442 Apartments |  | 442 Apartments | 442 Apartments | same as TARGET | same as TARGET |  |
| 443 Retail Property |  | 443 Retail Property | 443 Retail Property | same as TARGET | same as TARGET |  |
| 444 Vacation Properties |  | 444 Vacation Properties | 444 Vacation Properties | same as TARGET | same as TARGET |  |
| 445 Developmental Sites |  | 445 Developmental Sites | 445 Developmental Sites | same as TARGET | same as TARGET |  |
| 446 Hotel Properties |  | 446 Hotel Properties | 446 Hotel Properties | same as TARGET | same as TARGET |  |
| 447 Houses |  | 447 Houses | 447 Houses | same as TARGET | same as TARGET |  |
| 448 Industrial Property |  | 448 Industrial Property | 448 Industrial Property | same as TARGET | same as TARGET |  |
| 449 Land and Farms |  | 449 Land and Farms | 449 Land and Farms | same as TARGET | same as TARGET |  |
| 450 Office Property |  | 450 Office Property | 450 Office Property | same as TARGET | same as TARGET |  |
| 451 Real Estate Buying and Selling |  | 451 Real Estate Buying and Selling | 451 Real Estate Buying and Selling | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 148 Online Education (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 452 Real Estate Renting and Leasing |  | 452 Real Estate Renting and Leasing | 452 Real Estate Renting and Leasing | same as TARGET | same as TARGET |  |

</details>

## Religion & Spirituality

<details><summary>11 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 453[Parent1] Religion & Spirituality |  | 453[Parent1] Religion & Spirituality | 453[Parent1]* Religion & Spirituality | same as TARGET | same as TARGET |  |
| 454 Agnosticism |  | 454 Agnosticism | 454 Agnosticism | same as TARGET | same as TARGET |  |
| 455 Spirituality |  | 455 Spirituality | 455 Spirituality | same as TARGET | same as TARGET |  |
| 456 Astrology |  | 456 Astrology | 456 Astrology | same as TARGET | same as TARGET |  |
| 457 Atheism |  | 457 Atheism | 457 Atheism | same as TARGET | same as TARGET |  |
| 458 Buddhism |  | 458 Buddhism | 458 Buddhism | same as TARGET | same as TARGET |  |
| 459 Christianity |  | 459 Christianity | 459 Christianity | same as TARGET | same as TARGET |  |
| 460 Hinduism |  | 460 Hinduism | 460 Hinduism | same as TARGET | same as TARGET |  |
| 461 Islam |  | 461 Islam | 461 Islam | same as TARGET | same as TARGET |  |
| 462 Judaism |  | 462 Judaism | 462 Judaism | same as TARGET | same as TARGET |  |
| 463 Sikhism |  | 463 Sikhism | 463 Sikhism | same as TARGET | same as TARGET |  |

</details>

## Science

<details><summary>9 codes (click to show)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 464[Parent1] Science | Gained child Weather (390), moved from News and Politics; excluded here to keep the 2.2 meaning. | 464[Parent1] Science | 464[Parent1]* Science;<br>except<br>390 Weather | same as TARGET | same as TARGET |  |
| 465 Biological Sciences |  | 465 Biological Sciences | 465 Biological Sciences | same as TARGET | same as TARGET |  |
| 466 Chemistry |  | 466 Chemistry | 466 Chemistry | same as TARGET | same as TARGET |  |
| 467 Environment |  | 467 Environment | 467 Environment | same as TARGET | same as TARGET |  |
| 468 Genetics |  | 468 Genetics | 468 Genetics | same as TARGET | same as TARGET |  |
| 469 Geography |  | 469 Geography | 469 Geography | same as TARGET | same as TARGET |  |
| 470 Geology |  | 470 Geology | 470 Geology | same as TARGET | same as TARGET |  |
| 471 Physics |  | 471 Physics | 471 Physics | same as TARGET | same as TARGET |  |
| 472 Space and Astronomy |  | 472 Space and Astronomy | 472 Space and Astronomy | same as TARGET | same as TARGET |  |

</details>

## Shopping

<details><summary>10 codes (click to show)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 473[Parent1] Shopping | Gained Party Supplies and Decorations (161) from Events and Attractions. TARGET and AVOID-POST exclude it to preserve the old Shopping scope. AVOID-PRE includes it. | 473[Parent1] Shopping | 473[Parent1]* Shopping;<br>except<br>161 Party Supplies and Decorations | 473[Parent1]* Shopping;<br>1019 [v] Commerce | 473[Parent1]* Shopping;<br>except<br>161 Party Supplies and Decorations |  |
| 474 Coupons and Discounts |  | 474 Coupons and Discounts | 474 Coupons and Discounts | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 481 Sales and Promotions. |
| 475 Flower Shopping |  | 475 Flower Shopping | 475 Flower Shopping | same as TARGET | same as TARGET |  |
| 476 Gifts and Greetings Cards |  | 476 Gifts and Greetings Cards | 476 Gifts and Greetings Cards | same as TARGET | same as TARGET |  |
| 477 Grocery Shopping |  | 477 Grocery Shopping | 477 Grocery Shopping | same as TARGET | same as TARGET |  |
| 478 Holiday Shopping |  | 478 Holiday Shopping | 478 Holiday Shopping | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 476 Gifts and Greetings Cards; 278 Home Appliances (weak); 481 Sales and Promotions. For AVOID-POST: 476 Gifts and Greetings Cards; 278 Home Appliances (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 479 Household Supplies |  | 479 Household Supplies | 479 Household Supplies | same as TARGET | same as TARGET |  |
| 480 Lotteries and Scratchcards |  | 480 Lotteries and Scratchcards | 480 Lotteries and Scratchcards | same as TARGET | same as TARGET |  |
| 481 Sales and Promotions |  | 481 Sales and Promotions | 481 Sales and Promotions | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 1019 [v] Commerce. |
| 482 Children's Games and Toys |  | 482 Children's Games and Toys | 482 Children's Games and Toys | same as TARGET | same as TARGET |  |

</details>

## Sports

<details><summary>69 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 483[Parent1] Sports |  | 483[Parent1] Sports; 682 eSports | 483[Parent1]* Sports | same as TARGET | same as TARGET |  |
| 484 American Football |  | 484 American Football | 484 American Football | same as TARGET | same as TARGET |  |
| 485 Boxing |  | 485 Boxing | 485 Boxing | same as TARGET | same as TARGET |  |
| 486 Cheerleading |  | 486 Cheerleading | 486 Cheerleading | same as TARGET | same as TARGET |  |
| 487[Parent2] College Sports |  | 487[Parent2] College Sports | 487[Parent2]* College Sports | same as TARGET | same as TARGET |  |
| 488 College Football |  | 488 College Football | 488 College Football | same as TARGET | same as TARGET |  |
| 489 College Basketball |  | 489 College Basketball; 490 College Baseball | 489 College Basketball | same as TARGET | same as TARGET |  |
| 490 College Baseball |  | 490 College Baseball; 489 College Basketball | 490 College Baseball | same as TARGET | same as TARGET |  |
| 491 Cricket |  | 491 Cricket | 491 Cricket | same as TARGET | same as TARGET |  |
| 492 Cycling |  | 492 Cycling | 492 Cycling | same as TARGET | same as TARGET |  |
| 493 Darts |  | 493 Darts | 493 Darts | same as TARGET | same as TARGET |  |
| 494 Disabled Sports |  | 494 Disabled Sports | 494 Disabled Sports | same as TARGET | same as TARGET |  |
| 495 Diving |  | 495 Diving | 495 Diving | same as TARGET | same as TARGET |  |
| 496 Equine Sports |  | 496 Equine Sports | 496 Equine Sports | same as TARGET | same as TARGET |  |
| 497 Horse Racing |  | 497 Horse Racing | 497 Horse Racing | same as TARGET | same as TARGET |  |
| 498[Parent2] Extreme Sports |  | 498[Parent2] Extreme Sports | 498[Parent2]* Extreme Sports | same as TARGET | same as TARGET |  |
| 499 Canoeing and Kayaking |  | 499 Canoeing and Kayaking | 499 Canoeing and Kayaking | same as TARGET | same as TARGET |  |
| 500 Climbing |  | 500 Climbing | 500 Climbing | same as TARGET | same as TARGET |  |
| 501 Paintball |  | 501 Paintball | 501 Paintball | same as TARGET | same as TARGET |  |
| 502 Scuba Diving |  | 502 Scuba Diving | 502 Scuba Diving | same as TARGET | same as TARGET |  |
| 503 Skateboarding |  | 503 Skateboarding | 503 Skateboarding | same as TARGET | same as TARGET |  |
| 504 Snowboarding |  | 504 Snowboarding | 504 Snowboarding | same as TARGET | same as TARGET |  |
| 505 Surfing and Bodyboarding |  | 505 Surfing and Bodyboarding | 505 Surfing and Bodyboarding | same as TARGET | same as TARGET |  |
| 506 Waterskiing and Wakeboarding |  | 506 Waterskiing and Wakeboarding | 506 Waterskiing and Wakeboarding | same as TARGET | same as TARGET |  |
| 507 Australian Rules Football |  | 507 Australian Rules Football | 507 Australian Rules Football | same as TARGET | same as TARGET |  |
| 508 Fantasy Sports |  | 508 Fantasy Sports | 508 Fantasy Sports | same as TARGET | same as TARGET |  |
| 509 Field Hockey |  | 509 Field Hockey | 509 Field Hockey | same as TARGET | same as TARGET |  |
| 510 Figure Skating |  | 510 Figure Skating | 510 Figure Skating | same as TARGET | same as TARGET |  |
| 511 Fishing Sports |  | 511 Fishing Sports | 511 Fishing Sports | same as TARGET | same as TARGET |  |
| 512 Golf |  | 512 Golf | 512 Golf | same as TARGET | same as TARGET |  |
| 513 Gymnastics |  | 513 Gymnastics | 513 Gymnastics | same as TARGET | same as TARGET |  |
| 514 Hunting and Shooting |  | 514 Hunting and Shooting | 514 Hunting and Shooting | same as TARGET | same as TARGET |  |
| 515 Ice Hockey |  | 515 Ice Hockey | 515 Ice Hockey | same as TARGET | same as TARGET |  |
| 516 Inline Skating |  | 516 Inline Skating | 516 Inline Skating | same as TARGET | same as TARGET |  |
| 517 Lacrosse |  | 517 Lacrosse | 517 Lacrosse | same as TARGET | same as TARGET |  |
| 518[Parent2] Auto Racing |  | 518[Parent2] Auto Racing | 518[Parent2]* Auto Racing | same as TARGET | same as TARGET |  |
| 519 Motorcycle Sports |  | 519 Motorcycle Sports | 519 Motorcycle Sports | same as TARGET | same as TARGET |  |
| 520 Martial Arts |  | 520 Martial Arts | 520 Martial Arts | same as TARGET | same as TARGET |  |
| 521[Parent2] Olympic Sports |  | 521[Parent2] Olympic Sports | 521[Parent2]* Olympic Sports | same as TARGET | same as TARGET |  |
| 522 Summer Olympic Sports |  | 522 Summer Olympic Sports | 522 Summer Olympic Sports | same as TARGET | same as TARGET |  |
| 523 Winter Olympic Sports |  | 523 Winter Olympic Sports | 523 Winter Olympic Sports | same as TARGET | same as TARGET |  |
| 524 Poker and Professional Gambling |  | 524 Poker and Professional Gambling | 524 Poker and Professional Gambling | same as TARGET | same as TARGET | New in 3.1, also relevant for AVOID-PRE: ZJG29S Casino and Gambling Video Games. |
| 525 Rodeo |  | 525 Rodeo | 525 Rodeo | same as TARGET | same as TARGET |  |
| 526 Rowing |  | 526 Rowing | 526 Rowing | same as TARGET | same as TARGET |  |
| 527[Parent2] Rugby |  | 527[Parent2] Rugby | 527[Parent2]* Rugby | same as TARGET | same as TARGET |  |
| 528 Rugby League |  | 528 Rugby League | 528 Rugby League | same as TARGET | same as TARGET |  |
| 529 Rugby Union |  | 529 Rugby Union | 529 Rugby Union | same as TARGET | same as TARGET |  |
| 530 Sailing |  | 530 Sailing | 530 Sailing | same as TARGET | same as TARGET |  |
| 531 Skiing |  | 531 Skiing | 531 Skiing | same as TARGET | same as TARGET |  |
| 532 Snooker/Pool/Billiards |  | 532 Snooker/Pool/Billiards | 532 Snooker/Pool/Billiards | same as TARGET | same as TARGET |  |
| 533 Soccer |  | 533 Soccer | 533 Soccer | same as TARGET | same as TARGET |  |
| 534 Badminton |  | 534 Badminton | 534 Badminton | same as TARGET | same as TARGET |  |
| 535 Softball |  | 535 Softball | 535 Softball | same as TARGET | same as TARGET |  |
| 536 Squash |  | 536 Squash | 536 Squash | same as TARGET | same as TARGET |  |
| 537 Swimming |  | 537 Swimming | 537 Swimming | same as TARGET | same as TARGET |  |
| 538 Table Tennis |  | 538 Table Tennis | 538 Table Tennis | same as TARGET | same as TARGET |  |
| 539 Tennis |  | 539 Tennis | 539 Tennis | same as TARGET | same as TARGET |  |
| 540 Track and Field |  | 540 Track and Field | 540 Track and Field | same as TARGET | same as TARGET |  |
| 541 Volleyball |  | 541 Volleyball | 541 Volleyball | same as TARGET | same as TARGET |  |
| 542 Walking |  | 542 Walking | 542 Walking | same as TARGET | same as TARGET |  |
| 543 Water Polo |  | 543 Water Polo | 543 Water Polo | same as TARGET | same as TARGET |  |
| 544 Weightlifting |  | 544 Weightlifting | 544 Weightlifting | same as TARGET | same as TARGET |  |
| 545 Baseball |  | 545 Baseball | 545 Baseball | same as TARGET | same as TARGET |  |
| 546 Wrestling |  | 546 Wrestling | 546 Wrestling | same as TARGET | same as TARGET |  |
| 547 Basketball |  | 547 Basketball | 547 Basketball | same as TARGET | same as TARGET |  |
| 548 Beach Volleyball |  | 548 Beach Volleyball | 548 Beach Volleyball | same as TARGET | same as TARGET |  |
| 549 Bodybuilding |  | 549 Bodybuilding | 549 Bodybuilding | same as TARGET | same as TARGET |  |
| 550 Bowling |  | 550 Bowling | 550 Bowling | same as TARGET | same as TARGET |  |
| 551 Sports Equipment |  | 551 Sports Equipment | 551 Sports Equipment | same as TARGET | same as TARGET |  |

</details>

## Style & Fashion

<details><summary>44 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 552[Parent1] Style & Fashion |  | 552[Parent1] Style & Fashion | 552[Parent1]* Style & Fashion | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 551 Sports Equipment. |
| 553[Parent2] Beauty |  | 553[Parent2] Beauty | 553[Parent2]* Beauty | same as TARGET | same as TARGET |  |
| 554 Hair Care |  | 554 Hair Care | 554 Hair Care | same as TARGET | same as TARGET |  |
| 555 Makeup and Accessories |  | 555 Makeup and Accessories | 555 Makeup and Accessories | same as TARGET | same as TARGET |  |
| 556 Nail Care |  | 556 Nail Care | 556 Nail Care | same as TARGET | same as TARGET |  |
| 557 Natural and Organic Beauty |  | 557 Natural and Organic Beauty | 557 Natural and Organic Beauty | same as TARGET | same as TARGET |  |
| 558 Perfume and Fragrance |  | 558 Perfume and Fragrance | 558 Perfume and Fragrance | same as TARGET | same as TARGET |  |
| 559 Skin Care |  | 559 Skin Care | 559 Skin Care | same as TARGET | same as TARGET |  |
| 560[Parent2] Women's Fashion |  | 560[Parent2] Women's Fashion | 560[Parent2]* Women's Fashion | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 439 Celebrity Style; 551 Sports Equipment. |
| 561[Parent3] Women's Accessories |  | 561[Parent3] Women's Accessories | 561[Parent3]* Women's Accessories | same as TARGET | same as TARGET |  |
| 562 Women's Glasses |  | 562 Women's Glasses | 562 Women's Glasses | same as TARGET | same as TARGET |  |
| 563 Women's Handbags and Wallets |  | 563 Women's Handbags and Wallets | 563 Women's Handbags and Wallets | same as TARGET | same as TARGET |  |
| 564 Women's Hats and Scarves |  | 564 Women's Hats and Scarves | 564 Women's Hats and Scarves | same as TARGET | same as TARGET |  |
| 565 Women's Jewelry and Watches |  | 565 Women's Jewelry and Watches; 581 Men's Jewelry and Watches | 565 Women's Jewelry and Watches | same as TARGET | same as TARGET |  |
| 566[Parent3] Women's Clothing |  | 566[Parent3] Women's Clothing | 566[Parent3]* Women's Clothing | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 439 Celebrity Style. |
| 567 Women's Business Wear |  | 567 Women's Business Wear | 567 Women's Business Wear | same as TARGET | same as TARGET |  |
| 568 Women's Casual Wear |  | 568 Women's Casual Wear | 568 Women's Casual Wear | same as TARGET | same as TARGET |  |
| 569 Women's Formal Wear |  | 569 Women's Formal Wear | 569 Women's Formal Wear | same as TARGET | same as TARGET |  |
| 570 Women's Intimates and Sleepwear |  | 570 Women's Intimates and Sleepwear | 570 Women's Intimates and Sleepwear | same as TARGET | same as TARGET |  |
| 571 Women's Outerwear |  | 571 Women's Outerwear | 571 Women's Outerwear | same as TARGET | same as TARGET |  |
| 572 Women's Sportswear |  | 572 Women's Sportswear | 572 Women's Sportswear | same as TARGET | same as TARGET |  |
| 573 Women's Shoes and Footwear |  | 573 Women's Shoes and Footwear; 589 Men's Shoes and Footwear | 573 Women's Shoes and Footwear | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 551 Sports Equipment. |
| 574 Body Art |  | 574 Body Art | 574 Body Art | same as TARGET | same as TARGET |  |
| 575 Children's Clothing |  | 575 Children's Clothing | 575 Children's Clothing | same as TARGET | same as TARGET |  |
| 576 Designer Clothing |  | 576 Designer Clothing | 576 Designer Clothing | same as TARGET | same as TARGET |  |
| 577 Fashion Trends |  | 577 Fashion Trends | 577 Fashion Trends | same as TARGET | same as TARGET |  |
| 578 High Fashion |  | 578 High Fashion | 578 High Fashion | same as TARGET | same as TARGET |  |
| 579[Parent2] Men's Fashion |  | 579[Parent2] Men's Fashion | 579[Parent2]* Men's Fashion | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 551 Sports Equipment. |
| 580[Parent3] Men's Accessories |  | 580[Parent3] Men's Accessories | 580[Parent3]* Men's Accessories | same as TARGET | same as TARGET |  |
| 581 Men's Jewelry and Watches |  | 581 Men's Jewelry and Watches; 565 Women's Jewelry and Watches | 581 Men's Jewelry and Watches | same as TARGET | same as TARGET |  |
| 582[Parent3] Men's Clothing |  | 582[Parent3] Men's Clothing | 582[Parent3]* Men's Clothing | same as TARGET | same as TARGET |  |
| 583 Men's Business Wear |  | 583 Men's Business Wear | 583 Men's Business Wear | same as TARGET | same as TARGET |  |
| 584 Men's Casual Wear |  | 584 Men's Casual Wear | 584 Men's Casual Wear | same as TARGET | same as TARGET |  |
| 585 Men's Formal Wear |  | 585 Men's Formal Wear | 585 Men's Formal Wear | same as TARGET | same as TARGET |  |
| 586 Men's Outerwear |  | 586 Men's Outerwear | 586 Men's Outerwear | same as TARGET | same as TARGET |  |
| 587 Men's Sportswear |  | 587 Men's Sportswear | 587 Men's Sportswear | same as TARGET | same as TARGET |  |
| 588 Men's Underwear and Sleepwear |  | 588 Men's Underwear and Sleepwear | 588 Men's Underwear and Sleepwear | same as TARGET | same as TARGET |  |
| 589 Men's Shoes and Footwear |  | 589 Men's Shoes and Footwear; 573 Women's Shoes and Footwear | 589 Men's Shoes and Footwear | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 551 Sports Equipment. |
| 590[Parent2] Personal Care |  | 590[Parent2] Personal Care | 590[Parent2]* Personal Care | same as TARGET | same as TARGET |  |
| 591 Bath and Shower |  | 591 Bath and Shower | 591 Bath and Shower | same as TARGET | same as TARGET |  |
| 592 Deodorant and Antiperspirant |  | 592 Deodorant and Antiperspirant | 592 Deodorant and Antiperspirant | same as TARGET | same as TARGET |  |
| 593 Oral care |  | 593 Oral care | 593 Oral care | same as TARGET | same as TARGET |  |
| 594 Shaving |  | 594 Shaving | 594 Shaving | same as TARGET | same as TARGET |  |
| 595 Street Style |  | 595 Street Style | 595 Street Style | same as TARGET | same as TARGET |  |

</details>

## Technology & Computing

<details><summary>44 codes (click to show)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 596[Parent1] Technology & Computing | Gained Productivity (W3CW2J) and Maps & Navigation (WQC6HR) under Computer Software and Applications. | 596[Parent1] Technology & Computing | 596[Parent1]* Technology & Computing | same as TARGET | same as TARGET |  |
| 597 Artificial Intelligence |  | 597 Artificial Intelligence | 597 Artificial Intelligence | same as TARGET | same as TARGET |  |
| 598 Augmented Reality |  | 598 Augmented Reality | 598 Augmented Reality | same as TARGET | same as TARGET |  |
| 599[Parent2] Computing | Gained Productivity (W3CW2J) and Maps & Navigation (WQC6HR) under Computer Software and Applications. | 599[Parent2] Computing | 599[Parent2]* Computing | same as TARGET | same as TARGET |  |
| 600 Computer Networking |  | 600 Computer Networking | 600 Computer Networking | same as TARGET | same as TARGET |  |
| 601 Computer Peripherals |  | 601 Computer Peripherals | 601 Computer Peripherals | same as TARGET | same as TARGET |  |
| 602[Parent3] Computer Software and Applications | Gained two children, Productivity (W3CW2J) and Maps & Navigation (WQC6HR). | 602[Parent3] Computer Software and Applications | 602[Parent3]* Computer Software and Applications | same as TARGET | same as TARGET |  |
| 603 3-D Graphics |  | 603 3-D Graphics | 603 3-D Graphics | same as TARGET | same as TARGET |  |
| 604 Photo Editing Software |  | 604 Photo Editing Software | 604 Photo Editing Software | same as TARGET | same as TARGET |  |
| 605 Shareware and Freeware |  | 605 Shareware and Freeware | 605 Shareware and Freeware | same as TARGET | same as TARGET |  |
| 606 Video Software |  | 606 Video Software | 606 Video Software | same as TARGET | same as TARGET |  |
| 607 Web Conferencing |  | 607 Web Conferencing | 607 Web Conferencing | same as TARGET | same as TARGET |  |
| 608 Antivirus Software |  | 608 Antivirus Software | 608 Antivirus Software | same as TARGET | same as TARGET |  |
| 609 Browsers |  | 609 Browsers | 609 Browsers | same as TARGET | same as TARGET |  |
| 610 Computer Animation |  | 610 Computer Animation | 610 Computer Animation | same as TARGET | same as TARGET |  |
| 611 Databases |  | 611 Databases | 611 Databases | same as TARGET | same as TARGET |  |
| 612 Desktop Publishing |  | 612 Desktop Publishing | 612 Desktop Publishing | same as TARGET | same as TARGET |  |
| 613 Digital Audio |  | 613 Digital Audio | 613 Digital Audio | same as TARGET | same as TARGET |  |
| 614 Graphics Software |  | 614 Graphics Software | 614 Graphics Software | same as TARGET | same as TARGET |  |
| 615 Operating Systems |  | 615 Operating Systems | 615 Operating Systems | same as TARGET | same as TARGET |  |
| 616 Data Storage and Warehousing |  | 616 Data Storage and Warehousing | 616 Data Storage and Warehousing | same as TARGET | same as TARGET |  |
| 617 Desktops |  | 617 Desktops | 617 Desktops | same as TARGET | same as TARGET |  |
| 618 Information and Network Security |  | 618 Information and Network Security | 618 Information and Network Security | same as TARGET | same as TARGET |  |
| 619[Parent3] Internet |  | 619[Parent3] Internet | 619[Parent3]* Internet | same as TARGET | same as TARGET |  |
| 620 Cloud Computing |  | 620 Cloud Computing | 620 Cloud Computing | same as TARGET | same as TARGET |  |
| 621 Web Development |  | 621 Web Development | 621 Web Development | same as TARGET | same as TARGET |  |
| 622 Web Hosting |  | 622 Web Hosting | 622 Web Hosting | same as TARGET | same as TARGET |  |
| 623 Email |  | 623 Email | 623 Email | same as TARGET | same as TARGET |  |
| 624 Internet for Beginners |  | 624 Internet for Beginners | 624 Internet for Beginners | same as TARGET | same as TARGET |  |
| 625 Internet of Things |  | 625 Internet of Things | 625 Internet of Things | same as TARGET | same as TARGET |  |
| 626 IT and Internet Support |  | 626 IT and Internet Support | 626 IT and Internet Support | same as TARGET | same as TARGET |  |
| 627 Search |  | 627 Search | 627 Search | same as TARGET | same as TARGET |  |
| 628 Social Networking |  | 628 Social Networking | 628 Social Networking | same as TARGET | same as TARGET |  |
| 629 Web Design and HTML |  | 629 Web Design and HTML | 629 Web Design and HTML | same as TARGET | same as TARGET |  |
| 630 Laptops |  | 630 Laptops | 630 Laptops | same as TARGET | same as TARGET |  |
| 631 Programming Languages |  | 631 Programming Languages | 631 Programming Languages | same as TARGET | same as TARGET |  |
| 632[Parent2] Consumer Electronics |  | 632[Parent2] Consumer Electronics | 632[Parent2]* Consumer Electronics | same as TARGET | same as TARGET |  |
| 633 Cameras and Camcorders |  | 633 Cameras and Camcorders | 633 Cameras and Camcorders | same as TARGET | same as TARGET |  |
| 634 Home Entertainment Systems |  | 634 Home Entertainment Systems | 634 Home Entertainment Systems | same as TARGET | same as TARGET |  |
| 635 Smartphones |  | 635 Smartphones | 635 Smartphones | same as TARGET | same as TARGET |  |
| 636 Tablets and E-readers |  | 636 Tablets and E-readers | 636 Tablets and E-readers | same as TARGET | same as TARGET |  |
| 637 Wearable Technology |  | 637 Wearable Technology | 637 Wearable Technology | same as TARGET | same as TARGET |  |
| 638 Robotics |  | 638 Robotics | 638 Robotics | same as TARGET | same as TARGET |  |
| 639 Virtual Reality |  | 639 Virtual Reality | 639 Virtual Reality | same as TARGET | same as TARGET |  |

</details>

## Television

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 640[Parent1] Television | Moved under Entertainment. 640 now marks content ABOUT TV; the show itself is the Show form factor (C2UKBG), so both are needed. | 640 Television | 640 Television;<br>651 Reality TV;<br>C2UKBG[Parent3] [v] Show | same as TARGET | same as TARGET | Left out on weak evidence, for AVOID-PRE and AVOID-POST: 106 Media Industry (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines.<br>Left out in human review: 648 Factual; 649 Holiday; 652 Science Fiction; 642 Soap Opera. |
| 641 Animation TV | Same ID is now Genres > Animation & Anime. Show itself = Show form factor (C2UKBG) AND genre; articles about such shows = Television (640) AND genre (3.x implementation guidance). | (no match) | (<br>640 Television **[AND]**<br>641 Animation & Anime<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>641 Animation & Anime<br>) | same as TARGET | same as TARGET |  |
| 642 Soap Opera TV | Same ID is now Genres > Soap Opera. Show itself = Show form factor (C2UKBG) AND genre; articles about such shows = Television (640) AND genre (3.x implementation guidance). | 642 Soap Opera | (<br>640 Television **[AND]**<br>642 Soap Opera<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>642 Soap Opera<br>) | same as TARGET | same as TARGET |  |
| 643 Special Interest TV | Same ID is now Genres > Special Interest (Indie/Art House). Show itself = Show form factor (C2UKBG) AND genre; articles about such shows = Television (640) AND genre (3.x implementation guidance). | (no match) | (<br>640 Television **[AND]**<br>643 Special Interest (Indie/Art House)<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>643 Special Interest (Indie/Art House)<br>) | same as TARGET | same as TARGET |  |
| 644 Sports TV | Removed. Sports programmes = Show AND Sports; live games = Video Event AND Sports; articles = Television AND Sports. | (no match) | (<br>640 Television **[AND]**<br>483[Parent1]* Sports<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>483[Parent1]* Sports<br>);<br>(<br>Y2MK22 [v] Event **[AND]**<br>483[Parent1]* Sports<br>) | same as TARGET | same as TARGET |  |
| 645 Children's TV | Same ID is now Genres > Family/Children. Show itself = Show form factor (C2UKBG) AND genre; articles about such shows = Television (640) AND genre (3.x implementation guidance). | (no match) | (<br>640 Television **[AND]**<br>645 Family/Children<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>645 Family/Children<br>) | same as TARGET | same as TARGET |  |
| 646 Comedy TV | same ID, meaning widened from 'Comedy TV' to 'Comedy' in any medium. Show itself = Show form factor (C2UKBG) AND genre; articles about such shows = Television (640) AND genre (3.x implementation guidance). | (no match) | (<br>640 Television **[AND]**<br>646 Comedy<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>646 Comedy<br>) | same as TARGET | same as TARGET |  |
| 647 Drama TV | Same ID is now Genres > Drama. Show itself = Show form factor (C2UKBG) AND genre; articles about such shows = Television (640) AND genre (3.x implementation guidance). | (no match) | (<br>640 Television **[AND]**<br>647 Drama<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>647 Drama<br>) | TARGET +<br>640 Television | TARGET +<br>640 Television | Added on page evidence (Claude and Codex labels): 640 Television (AVOID columns). |
| 648 Factual TV | Same ID is now Genres > Factual. Show itself = Show form factor (C2UKBG) AND genre; articles about such shows = Television (640) AND genre (3.x implementation guidance). | 648 Factual | (<br>640 Television **[AND]**<br>648 Factual<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>648 Factual<br>) | same as TARGET | same as TARGET | Left out on weak evidence, for AVOID-PRE and AVOID-POST: 332 Documentary (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| 649 Holiday TV | Same ID is now Genres > Holiday. Show itself = Show form factor (C2UKBG) AND genre; articles about such shows = Television (640) AND genre (3.x implementation guidance). | 649 Holiday | (<br>640 Television **[AND]**<br>649 Holiday<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>649 Holiday<br>) | same as TARGET | same as TARGET |  |
| 650 Music TV | Same ID is now Genres > Music Video; music TV also has talk, chart and award shows. = Show AND Music, or Television AND Music. | (no match) | (<br>640 Television **[AND]**<br>338[Parent2] Music<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>338[Parent2] Music<br>) | same as TARGET | same as TARGET |  |
| 651 Reality TV | Moved from Television to Genres (SPSHQ5). | 651 Reality TV | 651 Reality TV | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 439 Celebrity Style; 640 Television. For AVOID-POST: 439 Celebrity Style. |
| 652 Science Fiction TV | Same ID is now Genres > Science Fiction. Show itself = Show form factor (C2UKBG) AND genre; articles about such shows = Television (640) AND genre (3.x implementation guidance). | 652 Science Fiction | (<br>640 Television **[AND]**<br>652 Science Fiction<br>);<br>(<br>C2UKBG[Parent3] [v] Show **[AND]**<br>652 Science Fiction<br>) | same as TARGET | same as TARGET |  |

## Travel

<details><summary>27 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 653[Parent1] Travel |  | 653[Parent1] Travel | 653[Parent1]* Travel | same as TARGET | same as TARGET |  |
| 654 Travel Accessories |  | 654 Travel Accessories | 654 Travel Accessories | same as TARGET | same as TARGET |  |
| 655[Parent2] Travel Locations |  | 655[Parent2] Travel Locations | 655[Parent2]* Travel Locations | same as TARGET | same as TARGET |  |
| 656 Africa Travel |  | 656 Africa Travel | 656 Africa Travel | same as TARGET | same as TARGET |  |
| 657 Asia Travel |  | 657 Asia Travel | 657 Asia Travel | same as TARGET | same as TARGET |  |
| 658 Australia and Oceania Travel |  | 658 Australia and Oceania Travel | 658 Australia and Oceania Travel | same as TARGET | same as TARGET |  |
| 659 Europe Travel |  | 659 Europe Travel | 659 Europe Travel | same as TARGET | same as TARGET |  |
| 660 North America Travel |  | 660 North America Travel | 660 North America Travel | same as TARGET | same as TARGET |  |
| 661 Polar Travel |  | 661 Polar Travel | 661 Polar Travel | same as TARGET | same as TARGET |  |
| 662 South America Travel |  | 662 South America Travel | 662 South America Travel | same as TARGET | same as TARGET |  |
| 663 Travel Preparation and Advice |  | 663 Travel Preparation and Advice | 663 Travel Preparation and Advice | same as TARGET | same as TARGET |  |
| 664[Parent2] Travel Type |  | 664[Parent2] Travel Type | 664[Parent2]* Travel Type | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 659 Europe Travel. |
| 665 Adventure Travel |  | 665 Adventure Travel | 665 Adventure Travel | same as TARGET | same as TARGET |  |
| 666 Family Travel |  | 666 Family Travel | 666 Family Travel | same as TARGET | same as TARGET |  |
| 667 Honeymoons and Getaways |  | 667 Honeymoons and Getaways | 667 Honeymoons and Getaways | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 659 Europe Travel. |
| 668 Hotels and Motels |  | 668 Hotels and Motels | 668 Hotels and Motels | same as TARGET | same as TARGET |  |
| 669 Rail Travel |  | 669 Rail Travel | 669 Rail Travel | same as TARGET | same as TARGET |  |
| 670 Road Trips |  | 670 Road Trips | 670 Road Trips | same as TARGET | same as TARGET |  |
| 671 Spas |  | 671 Spas | 671 Spas | same as TARGET | same as TARGET |  |
| 672 Air Travel |  | 672 Air Travel | 672 Air Travel | same as TARGET | same as TARGET |  |
| 673 Beach Travel |  | 673 Beach Travel | 673 Beach Travel | same as TARGET | same as TARGET |  |
| 674 Bed & Breakfasts |  | 674 Bed & Breakfasts | 674 Bed & Breakfasts | same as TARGET | same as TARGET |  |
| 675 Budget Travel |  | 675 Budget Travel | 675 Budget Travel | same as TARGET | same as TARGET |  |
| 676 Business Travel |  | 676 Business Travel | 676 Business Travel | same as TARGET | same as TARGET |  |
| 677 Camping |  | 677 Camping | 677 Camping | same as TARGET | same as TARGET |  |
| 678 Cruises |  | 678 Cruises | 678 Cruises | same as TARGET | same as TARGET |  |
| 679 Day Trips |  | 679 Day Trips | 679 Day Trips | same as TARGET | same as TARGET |  |

</details>

## Video Gaming

<details><summary>19 codes (click to show)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 680[Parent1] Video Gaming | Gained five video game genres under Video Game Genres, including Adult, Casino and Gambling, Family, Horror, and Racing. | 680[Parent1] Video Gaming | 680[Parent1]* Video Gaming | same as TARGET | same as TARGET |  |
| 681 Console Games |  | 681 Console Games | 681 Console Games | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 691 Action-Adventure Video Games; 680[Parent1] Video Gaming. |
| 682 eSports |  | 682 eSports; 483[Parent1] Sports | 682 eSports | same as TARGET | same as TARGET |  |
| 683 Mobile Games |  | 683 Mobile Games | 683 Mobile Games | same as TARGET | same as TARGET |  |
| 684 PC Games |  | 684 PC Games | 684 PC Games | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 686 Action Video Games; 687 Role-Playing Video Games; 680[Parent1] Video Gaming. |
| 685[Parent2] Video Game Genres | Added Adult, Casino and Gambling, Family, Horror, and Racing Video Games as children. | 685[Parent2] Video Game Genres | 685[Parent2]* Video Game Genres | same as TARGET | same as TARGET |  |
| 686 Action Video Games |  | 686 Action Video Games | 686 Action Video Games | same as TARGET | same as TARGET |  |
| 687 Role-Playing Video Games |  | 687 Role-Playing Video Games | 687 Role-Playing Video Games | same as TARGET | same as TARGET |  |
| 688 Simulation Video Games |  | 688 Simulation Video Games | 688 Simulation Video Games | same as TARGET | same as TARGET |  |
| 689 Sports Video Games |  | 689 Sports Video Games | 689 Sports Video Games | same as TARGET | same as TARGET |  |
| 690 Strategy Video Games |  | 690 Strategy Video Games | 690 Strategy Video Games | same as TARGET | same as TARGET |  |
| 691 Action-Adventure Video Games |  | 691 Action-Adventure Video Games | 691 Action-Adventure Video Games | same as TARGET | same as TARGET |  |
| 692 Adventure Video Games |  | 692 Adventure Video Games | 692 Adventure Video Games | same as TARGET | same as TARGET |  |
| 693 Casual Games |  | 693 Casual Games | 693 Casual Games | same as TARGET | same as TARGET |  |
| 694 Educational Video Games |  | 694 Educational Video Games | 694 Educational Video Games | same as TARGET | same as TARGET |  |
| 695 Exercise and Fitness Video Games |  | 695 Exercise and Fitness Video Games | 695 Exercise and Fitness Video Games | same as TARGET | same as TARGET |  |
| 696 MMOs |  | 696 MMOs | 696 MMOs | same as TARGET | same as TARGET |  |
| 697 Music and Party Video Games |  | 697 Music and Party Video Games | 697 Music and Party Video Games | same as TARGET | same as TARGET |  |
| 698 Puzzle Video Games |  | 698 Puzzle Video Games | 698 Puzzle Video Games | same as TARGET | same as TARGET |  |

</details>

## Sensitive Topics

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 6i4dB6 Spam or Harmful Content |  | 6i4dB6 Spam or Harmful Content | 6i4dB6 Spam or Harmful Content | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 618 Information and Network Security. |
| 8FD8nI Terrorism |  | 8FD8nI Terrorism | 8FD8nI Terrorism | same as TARGET | same as TARGET |  |
| HxqYV1 Hate speech & acts of aggression | Name normalised (GARM category). | (no match) | HxqYV1 Hate Speech and Acts of Aggression | same as TARGET | same as TARGET |  |
| I4GWl6 Death, Injury, or Military Conflict |  | I4GWl6 Death, Injury, or Military Conflict | I4GWl6 Death, Injury, or Military Conflict | TARGET +<br>389 War and Conflicts | TARGET +<br>389 War and Conflicts | One-to-one code: TARGET keeps it. Added on page evidence (Claude and Codex labels): 389 War and Conflicts (AVOID-PRE and AVOID-POST). Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 187 Bereavement; 381 Disasters. |
| Rm3SiT Adult & Explicit Sexual Content |  | Rm3SiT Adult & Explicit Sexual Content | Rm3SiT Adult & Explicit Sexual Content | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE and AVOID-POST: 307[Parent3] Sexual Health.<br>New in 3.1, also relevant for AVOID-PRE: MQ2XML Adult Video Games. |
| XtODT3 Crime & Harmful acts to individuals and Society and Human Right Violations | Name normalised (GARM category). | (no match) | (<br>XtODT3 Crime & Harmful Acts to Individuals, Society & Human Right Violations **[AND]**<br>380 Crime<br>);<br>(<br>XtODT3 Crime & Harmful Acts to Individuals, Society & Human Right Violations **[AND]**<br>383 Law<br>) | XtODT3 Crime & Harmful Acts to Individuals, Society & Human Right Violations;<br>380 Crime;<br>I4GWl6 Death, Injury, or Military Conflict;<br>KHPC5A True Crime | XtODT3 Crime & Harmful Acts to Individuals, Society & Human Right Violations;<br>380 Crime | Narrowed on page evidence (Claude and Codex labels): TARGET keeps XtODT3 only together with 380 Crime or 383 Law; the AVOID columns keep it on its own. |
| Z7rJBM Sensitive Social Issues | Renamed 'Debated Sensitive Social Issues' (GARM wording). | Z7rJBM Debated Sensitive Social Issues | Z7rJBM Debated Sensitive Social Issues | TARGET +<br>89 Job Market;<br>383 Law;<br>301 Mental Health;<br>302[Parent3] Reproductive Health | same as TARGET | Left out on weak evidence, for AVOID-PRE and AVOID-POST: 438 Celebrity Scandal (weak). (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |
| avbNf2 Arms & Ammunition |  | avbNf2 Arms & Ammunition | avbNf2 Arms & Ammunition | same as TARGET | same as TARGET |  |
| j9PaO9 Obscenity and Profanity |  | j9PaO9 Obscenity and Profanity | j9PaO9 Obscenity and Profanity | same as TARGET | same as TARGET |  |
| mm3UXx Online piracy | Name normalised (GARM category). | mm3UXx Online Piracy | mm3UXx Online Piracy | same as TARGET | same as TARGET |  |
| pg0WhF Illegal Drugs/Tobacco/eCigarettes/ Vaping/Alcohol | Name normalised (GARM category). | (no match) | pg0WhF Illegal Drugs, Tobacco, eCigarettes, Vaping, Alcohol | TARGET +<br>211 Alcoholic Beverages | same as TARGET |  |
| v9i3On[Parent1] Sensitive Topics |  | v9i3On[Parent1] Sensitive Topics | v9i3On[Parent1]* Sensitive Topics | same as TARGET | same as TARGET | One-to-one code: all three columns keep it. Our page evidence also suggested adding, for AVOID-PRE: 211 Alcoholic Beverages; 187 Bereavement; 438 Celebrity Scandal (weak); 380 Crime; 381 Disasters; 618 Information and Network Security; 89 Job Market; 383 Law; 301 Mental Health; 302[Parent3] Reproductive Health; 307[Parent3] Sexual Health; 389 War and Conflicts. For AVOID-POST: 211 Alcoholic Beverages; 187 Bereavement; 438 Celebrity Scandal (weak); 380 Crime; 381 Disasters; 618 Information and Network Security; 89 Job Market; 301 Mental Health; 302[Parent3] Reproductive Health; 307[Parent3] Sexual Health; 389 War and Conflicts. (weak) = seen on fewer than 5 pages and proposed by fewer than half of the mapping engines. |


# 2.2 codes that are not topics

In 2.2 these codes were in the same file as the topics. In 3.x they are 3.0 Descriptive Vectors, or ISO codes for language and country, so all three uses get the same mapping.

## Content Channel

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 1000[Parent1] Content Channel | Renamed 'Content Environment' (3.0 vector: Content Environment). | — | 1000[Parent1]* [v] Content Environment | same as TARGET | same as TARGET |  |
| 1001 Editorial/Professional | No equivalent in the 3.0 vectors. | — | (none) | (none) | (none) |  |
| 1002 Email |  | — | 1002 [v] Email | same as TARGET | same as TARGET |  |
| 1003 Forum/Community |  | — | 1003 [v] Forum/Community | same as TARGET | same as TARGET |  |
| 1004 Game |  | — | 1004 [v] Game | same as TARGET | same as TARGET |  |
| 1005 Marketplace/eCommerce |  | — | 1005 [v] Marketplace/eCommerce | same as TARGET | same as TARGET |  |
| 1006 Search Engine/Listings |  | — | 1006 [v] Search Engine/Listings | same as TARGET | same as TARGET |  |
| 1007 Social |  | — | 1007 [v] Social | same as TARGET | same as TARGET |  |
| 1008 Utility/Online Tool |  | — | 1008 [v] Utility/Online Tool | same as TARGET | same as TARGET |  |
| 1009 Voice Activated Channels |  | — | 1009 [v] Voice Activated Channels | same as TARGET | same as TARGET |  |

## Content Type

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 1010[Parent1] Content Type | Renamed 'Content Purpose' (3.0 vector: Content Purpose). | — | 1010[Parent1]* [v] Content Purpose | same as TARGET | same as TARGET |  |
| 1011 Academic/ResearchConent | Renamed 'Academic/Research Content' (3.0 vector: Content Purpose > Informational > Academic/ResearchConent). | — | 1011 [v] Academic/Research Content | same as TARGET | same as TARGET |  |
| 1012 Chat/IM/Comments | Renamed 'Conversational' (3.0 vector: Content Purpose > Conversational). | — | 1012 [v] Conversational | same as TARGET | same as TARGET |  |
| 1013 Educational Content |  | — | 1013 [v] Educational Content | same as TARGET | same as TARGET |  |
| 1014 Entertainment Content |  | — | 1014 [v] Entertainment Content | same as TARGET | same as TARGET |  |
| 1015 Feature | No equivalent in the 3.0 vectors. | — | (none) | (none) | (none) |  |
| 1016 General Social | No equivalent in the 3.0 vectors. | — | (none) | (none) | (none) |  |
| 1017 Instructional Content |  | — | 1017 [v] Instructional Content | same as TARGET | same as TARGET |  |
| 1018 Interactive Content | No equivalent in the 3.0 vectors. | — | (none) | (none) | (none) |  |
| 1019 Listings/Classifieds/Product Listings/Search Results | Renamed 'Commerce' (3.0 vector: Content Purpose > Commerce). | — | 1019 [v] Commerce | same as TARGET | same as TARGET |  |
| 1020 News |  | — | 1020 [v] News | same as TARGET | same as TARGET |  |
| 1021 Review |  | — | 1021 [v] Review | same as TARGET | same as TARGET |  |

## Content Media Format

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 1022[Parent1] Content Media Format | Renamed 'Content Form Factor' (3.0 vector: Content Form Factor). | — | 1022[Parent1]* [v] Content Form Factor | same as TARGET | same as TARGET |  |
| 1023 Audio |  | — | 1023[Parent2]* [v] Audio | same as TARGET | same as TARGET |  |
| 1024 Images/Galleries |  | — | 1024 [v] Images/Galleries | same as TARGET | same as TARGET |  |
| 1025 Interactive | No equivalent in the 3.0 vectors. | — | (none) | (none) | (none) |  |
| 1026 Mixed |  | — | 1026 [v] Mixed | same as TARGET | same as TARGET |  |
| 1027 Textual |  | — | 1027 [v] Textual | same as TARGET | same as TARGET |  |
| 1028 Video |  | — | 1028[Parent2]* [v] Video | same as TARGET | same as TARGET |  |
| 1029 VR/AR |  | — | 1029 [v] VR/AR | same as TARGET | same as TARGET |  |

## Content Language

<details><summary>185 codes (click to show)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 1030[Parent1] Content Language | Renamed '*Content Language Extension' (3.0 vector: *Content Language Extension). | — | 1030 [v] *Content Language Extension | same as TARGET | same as TARGET |  |
| 1031 Afar | Replaced by the ISO 639-1 code aa. | — | 1030 [v] *Content Language Extension = aa | same as TARGET | same as TARGET |  |
| 1032 Abkhaz | Replaced by the ISO 639-1 code ab. | — | 1030 [v] *Content Language Extension = ab | same as TARGET | same as TARGET |  |
| 1033 Avestan | Replaced by the ISO 639-1 code ae. | — | 1030 [v] *Content Language Extension = ae | same as TARGET | same as TARGET |  |
| 1034 Afrikaans | Replaced by the ISO 639-1 code af. | — | 1030 [v] *Content Language Extension = af | same as TARGET | same as TARGET |  |
| 1035 Akan | Replaced by the ISO 639-1 code ak. | — | 1030 [v] *Content Language Extension = ak | same as TARGET | same as TARGET |  |
| 1036 Amharic | Replaced by the ISO 639-1 code am. | — | 1030 [v] *Content Language Extension = am | same as TARGET | same as TARGET |  |
| 1037 Aragonese | Replaced by the ISO 639-1 code an. | — | 1030 [v] *Content Language Extension = an | same as TARGET | same as TARGET |  |
| 1038 Arabic | Replaced by the ISO 639-1 code ar. | — | 1030 [v] *Content Language Extension = ar | same as TARGET | same as TARGET |  |
| 1039 Assamese | Replaced by the ISO 639-1 code as. | — | 1030 [v] *Content Language Extension = as | same as TARGET | same as TARGET |  |
| 1040 Avaric | Replaced by the ISO 639-1 code av. | — | 1030 [v] *Content Language Extension = av | same as TARGET | same as TARGET |  |
| 1041 Aymara | Replaced by the ISO 639-1 code ay. | — | 1030 [v] *Content Language Extension = ay | same as TARGET | same as TARGET |  |
| 1042 Azerbaijani | Replaced by the ISO 639-1 code az. | — | 1030 [v] *Content Language Extension = az | same as TARGET | same as TARGET |  |
| 1043 Bashkir | Replaced by the ISO 639-1 code ba. | — | 1030 [v] *Content Language Extension = ba | same as TARGET | same as TARGET |  |
| 1044 Belarusian | Replaced by the ISO 639-1 code be. | — | 1030 [v] *Content Language Extension = be | same as TARGET | same as TARGET |  |
| 1045 Bulgarian | Replaced by the ISO 639-1 code bg. | — | 1030 [v] *Content Language Extension = bg | same as TARGET | same as TARGET |  |
| 1046 Bihari | No current ISO 639 alpha-2 equivalent. The legacy code bh is deprecated. | — | (none) | (none) | (none) |  |
| 1047 Bislama | Replaced by the ISO 639-1 code bi. | — | 1030 [v] *Content Language Extension = bi | same as TARGET | same as TARGET |  |
| 1048 Bambara | Replaced by the ISO 639-1 code bm. | — | 1030 [v] *Content Language Extension = bm | same as TARGET | same as TARGET |  |
| 1049 Bengali | Replaced by the ISO 639-1 code bn. | — | 1030 [v] *Content Language Extension = bn | same as TARGET | same as TARGET |  |
| 1050 Tibetan | Replaced by the ISO 639-1 code bo. | — | 1030 [v] *Content Language Extension = bo | same as TARGET | same as TARGET |  |
| 1051 Breton | Replaced by the ISO 639-1 code br. | — | 1030 [v] *Content Language Extension = br | same as TARGET | same as TARGET |  |
| 1052 Bosnian | Replaced by the ISO 639-1 code bs. | — | 1030 [v] *Content Language Extension = bs | same as TARGET | same as TARGET |  |
| 1053 Catalan | Replaced by the ISO 639-1 code ca. | — | 1030 [v] *Content Language Extension = ca | same as TARGET | same as TARGET |  |
| 1054 Chechen | Replaced by the ISO 639-1 code ce. | — | 1030 [v] *Content Language Extension = ce | same as TARGET | same as TARGET |  |
| 1055 Chamorro | Replaced by the ISO 639-1 code ch. | — | 1030 [v] *Content Language Extension = ch | same as TARGET | same as TARGET |  |
| 1056 Corsican | Replaced by the ISO 639-1 code co. | — | 1030 [v] *Content Language Extension = co | same as TARGET | same as TARGET |  |
| 1057 Cree | Replaced by the ISO 639-1 code cr. | — | 1030 [v] *Content Language Extension = cr | same as TARGET | same as TARGET |  |
| 1058 Czech | Replaced by the ISO 639-1 code cs. | — | 1030 [v] *Content Language Extension = cs | same as TARGET | same as TARGET |  |
| 1059 Old Church Slavonic | Replaced by the ISO 639-1 code cu. | — | 1030 [v] *Content Language Extension = cu | same as TARGET | same as TARGET |  |
| 1060 Chuvash | Replaced by the ISO 639-1 code cv. | — | 1030 [v] *Content Language Extension = cv | same as TARGET | same as TARGET |  |
| 1061 Welsh | Replaced by the ISO 639-1 code cy. | — | 1030 [v] *Content Language Extension = cy | same as TARGET | same as TARGET |  |
| 1062 Danish | Replaced by the ISO 639-1 code da. | — | 1030 [v] *Content Language Extension = da | same as TARGET | same as TARGET |  |
| 1063 German | Replaced by the ISO 639-1 code de. | — | 1030 [v] *Content Language Extension = de | same as TARGET | same as TARGET |  |
| 1064 Divehi | Replaced by the ISO 639-1 code dv. | — | 1030 [v] *Content Language Extension = dv | same as TARGET | same as TARGET |  |
| 1065 Dzongkha | Replaced by the ISO 639-1 code dz. | — | 1030 [v] *Content Language Extension = dz | same as TARGET | same as TARGET |  |
| 1066 Ewe | Replaced by the ISO 639-1 code ee. | — | 1030 [v] *Content Language Extension = ee | same as TARGET | same as TARGET |  |
| 1067 Greek | Replaced by the ISO 639-1 code el. | — | 1030 [v] *Content Language Extension = el | same as TARGET | same as TARGET |  |
| 1068 English | Replaced by the ISO 639-1 code en. | — | 1030 [v] *Content Language Extension = en | same as TARGET | same as TARGET |  |
| 1069 Esperanto | Replaced by the ISO 639-1 code eo. | — | 1030 [v] *Content Language Extension = eo | same as TARGET | same as TARGET |  |
| 1070 Spanish | Replaced by the ISO 639-1 code es. | — | 1030 [v] *Content Language Extension = es | same as TARGET | same as TARGET |  |
| 1071 Estonian | Replaced by the ISO 639-1 code et. | — | 1030 [v] *Content Language Extension = et | same as TARGET | same as TARGET |  |
| 1072 Basque | Replaced by the ISO 639-1 code eu. | — | 1030 [v] *Content Language Extension = eu | same as TARGET | same as TARGET |  |
| 1073 Farsi | Replaced by the ISO 639-1 code fa. | — | 1030 [v] *Content Language Extension = fa | same as TARGET | same as TARGET |  |
| 1074 Fula | Replaced by the ISO 639-1 code ff. | — | 1030 [v] *Content Language Extension = ff | same as TARGET | same as TARGET |  |
| 1075 Finnish | Replaced by the ISO 639-1 code fi. | — | 1030 [v] *Content Language Extension = fi | same as TARGET | same as TARGET |  |
| 1076 Fijian | Replaced by the ISO 639-1 code fj. | — | 1030 [v] *Content Language Extension = fj | same as TARGET | same as TARGET |  |
| 1077 Faroese | Replaced by the ISO 639-1 code fo. | — | 1030 [v] *Content Language Extension = fo | same as TARGET | same as TARGET |  |
| 1078 French | Replaced by the ISO 639-1 code fr. | — | 1030 [v] *Content Language Extension = fr | same as TARGET | same as TARGET |  |
| 1079 Western Frisian | Replaced by the ISO 639-1 code fy. | — | 1030 [v] *Content Language Extension = fy | same as TARGET | same as TARGET |  |
| 1080 Irish | Replaced by the ISO 639-1 code ga. | — | 1030 [v] *Content Language Extension = ga | same as TARGET | same as TARGET |  |
| 1081 Scottish Gaelic | Replaced by the ISO 639-1 code gd. | — | 1030 [v] *Content Language Extension = gd | same as TARGET | same as TARGET |  |
| 1082 Galician | Replaced by the ISO 639-1 code gl. | — | 1030 [v] *Content Language Extension = gl | same as TARGET | same as TARGET |  |
| 1083 Guarani | Replaced by the ISO 639-1 code gn. | — | 1030 [v] *Content Language Extension = gn | same as TARGET | same as TARGET |  |
| 1084 Gujarati | Replaced by the ISO 639-1 code gu. | — | 1030 [v] *Content Language Extension = gu | same as TARGET | same as TARGET |  |
| 1085 Manx | Replaced by the ISO 639-1 code gv. | — | 1030 [v] *Content Language Extension = gv | same as TARGET | same as TARGET |  |
| 1086 Hausa | Replaced by the ISO 639-1 code ha. | — | 1030 [v] *Content Language Extension = ha | same as TARGET | same as TARGET |  |
| 1087 Hebrew | Replaced by the ISO 639-1 code he. | — | 1030 [v] *Content Language Extension = he | same as TARGET | same as TARGET |  |
| 1088 Hindi | Replaced by the ISO 639-1 code hi. | — | 1030 [v] *Content Language Extension = hi | same as TARGET | same as TARGET |  |
| 1089 Hiri Motu | Replaced by the ISO 639-1 code ho. | — | 1030 [v] *Content Language Extension = ho | same as TARGET | same as TARGET |  |
| 1090 Croatian | Replaced by the ISO 639-1 code hr. | — | 1030 [v] *Content Language Extension = hr | same as TARGET | same as TARGET |  |
| 1091 Haitian | Replaced by the ISO 639-1 code ht. | — | 1030 [v] *Content Language Extension = ht | same as TARGET | same as TARGET |  |
| 1092 Hungarian | Replaced by the ISO 639-1 code hu. | — | 1030 [v] *Content Language Extension = hu | same as TARGET | same as TARGET |  |
| 1093 Armenian | Replaced by the ISO 639-1 code hy. | — | 1030 [v] *Content Language Extension = hy | same as TARGET | same as TARGET |  |
| 1094 Herero | Replaced by the ISO 639-1 code hz. | — | 1030 [v] *Content Language Extension = hz | same as TARGET | same as TARGET |  |
| 1095 Interlingua | Replaced by the ISO 639-1 code ia. | — | 1030 [v] *Content Language Extension = ia | same as TARGET | same as TARGET |  |
| 1096 Indonesian | Replaced by the ISO 639-1 code id. | — | 1030 [v] *Content Language Extension = id | same as TARGET | same as TARGET |  |
| 1097 Interlingue | Replaced by the ISO 639-1 code ie. | — | 1030 [v] *Content Language Extension = ie | same as TARGET | same as TARGET |  |
| 1098 Igbo | Replaced by the ISO 639-1 code ig. | — | 1030 [v] *Content Language Extension = ig | same as TARGET | same as TARGET |  |
| 1099 Nuosu | Replaced by the ISO 639-1 code ii. | — | 1030 [v] *Content Language Extension = ii | same as TARGET | same as TARGET |  |
| 1100 Inupiaq | Replaced by the ISO 639-1 code ik. | — | 1030 [v] *Content Language Extension = ik | same as TARGET | same as TARGET |  |
| 1101 Ido | Replaced by the ISO 639-1 code io. | — | 1030 [v] *Content Language Extension = io | same as TARGET | same as TARGET |  |
| 1102 Icelandic | Replaced by the ISO 639-1 code is. | — | 1030 [v] *Content Language Extension = is | same as TARGET | same as TARGET |  |
| 1103 Italian | Replaced by the ISO 639-1 code it. | — | 1030 [v] *Content Language Extension = it | same as TARGET | same as TARGET |  |
| 1104 Inuktitut | Replaced by the ISO 639-1 code iu. | — | 1030 [v] *Content Language Extension = iu | same as TARGET | same as TARGET |  |
| 1105 Japanese | Replaced by the ISO 639-1 code ja. | — | 1030 [v] *Content Language Extension = ja | same as TARGET | same as TARGET |  |
| 1106 Javanese | Replaced by the ISO 639-1 code jv. | — | 1030 [v] *Content Language Extension = jv | same as TARGET | same as TARGET |  |
| 1107 Georgian | Replaced by the ISO 639-1 code ka. | — | 1030 [v] *Content Language Extension = ka | same as TARGET | same as TARGET |  |
| 1108 Kongo | Replaced by the ISO 639-1 code kg. | — | 1030 [v] *Content Language Extension = kg | same as TARGET | same as TARGET |  |
| 1109 Kikuyu | Replaced by the ISO 639-1 code ki. | — | 1030 [v] *Content Language Extension = ki | same as TARGET | same as TARGET |  |
| 1110 Kwanyama | Replaced by the ISO 639-1 code kj. | — | 1030 [v] *Content Language Extension = kj | same as TARGET | same as TARGET |  |
| 1111 Kazakh | Replaced by the ISO 639-1 code kk. | — | 1030 [v] *Content Language Extension = kk | same as TARGET | same as TARGET |  |
| 1112 Kalaallisut | Replaced by the ISO 639-1 code kl. | — | 1030 [v] *Content Language Extension = kl | same as TARGET | same as TARGET |  |
| 1113 Khmer | Replaced by the ISO 639-1 code km. | — | 1030 [v] *Content Language Extension = km | same as TARGET | same as TARGET |  |
| 1114 Kannada | Replaced by the ISO 639-1 code kn. | — | 1030 [v] *Content Language Extension = kn | same as TARGET | same as TARGET |  |
| 1115 Korean | Replaced by the ISO 639-1 code ko. | — | 1030 [v] *Content Language Extension = ko | same as TARGET | same as TARGET |  |
| 1116 Kanuri | Replaced by the ISO 639-1 code kr. | — | 1030 [v] *Content Language Extension = kr | same as TARGET | same as TARGET |  |
| 1117 Kashmiri | Replaced by the ISO 639-1 code ks. | — | 1030 [v] *Content Language Extension = ks | same as TARGET | same as TARGET |  |
| 1118 Kurdish | Replaced by the ISO 639-1 code ku. | — | 1030 [v] *Content Language Extension = ku | same as TARGET | same as TARGET |  |
| 1119 Komi | Replaced by the ISO 639-1 code kv. | — | 1030 [v] *Content Language Extension = kv | same as TARGET | same as TARGET |  |
| 1120 Cornish | Replaced by the ISO 639-1 code kw. | — | 1030 [v] *Content Language Extension = kw | same as TARGET | same as TARGET |  |
| 1121 Kyrgyz | Replaced by the ISO 639-1 code ky. | — | 1030 [v] *Content Language Extension = ky | same as TARGET | same as TARGET |  |
| 1122 Latin | Replaced by the ISO 639-1 code la. | — | 1030 [v] *Content Language Extension = la | same as TARGET | same as TARGET |  |
| 1123 Luxembourgish | Replaced by the ISO 639-1 code lb. | — | 1030 [v] *Content Language Extension = lb | same as TARGET | same as TARGET |  |
| 1124 Ganda | Replaced by the ISO 639-1 code lg. | — | 1030 [v] *Content Language Extension = lg | same as TARGET | same as TARGET |  |
| 1125 Limburgish | Replaced by the ISO 639-1 code li. | — | 1030 [v] *Content Language Extension = li | same as TARGET | same as TARGET |  |
| 1126 Lingala | Replaced by the ISO 639-1 code ln. | — | 1030 [v] *Content Language Extension = ln | same as TARGET | same as TARGET |  |
| 1127 Lao | Replaced by the ISO 639-1 code lo. | — | 1030 [v] *Content Language Extension = lo | same as TARGET | same as TARGET |  |
| 1128 Lithuanian | Replaced by the ISO 639-1 code lt. | — | 1030 [v] *Content Language Extension = lt | same as TARGET | same as TARGET |  |
| 1129 Luba-Katanga | Replaced by the ISO 639-1 code lu. | — | 1030 [v] *Content Language Extension = lu | same as TARGET | same as TARGET |  |
| 1130 Latvian | Replaced by the ISO 639-1 code lv. | — | 1030 [v] *Content Language Extension = lv | same as TARGET | same as TARGET |  |
| 1131 Malagasy | Replaced by the ISO 639-1 code mg. | — | 1030 [v] *Content Language Extension = mg | same as TARGET | same as TARGET |  |
| 1132 Marshallese | Replaced by the ISO 639-1 code mh. | — | 1030 [v] *Content Language Extension = mh | same as TARGET | same as TARGET |  |
| 1133 Māori | Replaced by the ISO 639-1 code mi. | — | 1030 [v] *Content Language Extension = mi | same as TARGET | same as TARGET |  |
| 1134 Macedonian | Replaced by the ISO 639-1 code mk. | — | 1030 [v] *Content Language Extension = mk | same as TARGET | same as TARGET |  |
| 1135 Malayalam | Replaced by the ISO 639-1 code ml. | — | 1030 [v] *Content Language Extension = ml | same as TARGET | same as TARGET |  |
| 1136 Mongolian | Replaced by the ISO 639-1 code mn. | — | 1030 [v] *Content Language Extension = mn | same as TARGET | same as TARGET |  |
| 1137 Marathi | Replaced by the ISO 639-1 code mr. | — | 1030 [v] *Content Language Extension = mr | same as TARGET | same as TARGET |  |
| 1138 Malay | Replaced by the ISO 639-1 code ms. | — | 1030 [v] *Content Language Extension = ms | same as TARGET | same as TARGET |  |
| 1139 Maltese | Replaced by the ISO 639-1 code mt. | — | 1030 [v] *Content Language Extension = mt | same as TARGET | same as TARGET |  |
| 1140 Burmese | Replaced by the ISO 639-1 code my. | — | 1030 [v] *Content Language Extension = my | same as TARGET | same as TARGET |  |
| 1141 Nauruan | Replaced by the ISO 639-1 code na. | — | 1030 [v] *Content Language Extension = na | same as TARGET | same as TARGET |  |
| 1142 Norwegian Bokmal | Replaced by the ISO 639-1 code nb. | — | 1030 [v] *Content Language Extension = nb | same as TARGET | same as TARGET |  |
| 1143 Northern Ndebele | Replaced by the ISO 639-1 code nd. | — | 1030 [v] *Content Language Extension = nd | same as TARGET | same as TARGET |  |
| 1144 Nepali | Replaced by the ISO 639-1 code ne. | — | 1030 [v] *Content Language Extension = ne | same as TARGET | same as TARGET |  |
| 1145 Ndonga | Replaced by the ISO 639-1 code ng. | — | 1030 [v] *Content Language Extension = ng | same as TARGET | same as TARGET |  |
| 1146 Dutch | Replaced by the ISO 639-1 code nl. | — | 1030 [v] *Content Language Extension = nl | same as TARGET | same as TARGET |  |
| 1147 Norwegian Nynorsk | Replaced by the ISO 639-1 code nn. | — | 1030 [v] *Content Language Extension = nn | same as TARGET | same as TARGET |  |
| 1148 Norwegian | Replaced by the ISO 639-1 code no. | — | 1030 [v] *Content Language Extension = no | same as TARGET | same as TARGET |  |
| 1149 Southern Ndebele | Replaced by the ISO 639-1 code nr. | — | 1030 [v] *Content Language Extension = nr | same as TARGET | same as TARGET |  |
| 1150 Navajo | Replaced by the ISO 639-1 code nv. | — | 1030 [v] *Content Language Extension = nv | same as TARGET | same as TARGET |  |
| 1151 Chichewa | Replaced by the ISO 639-1 code ny. | — | 1030 [v] *Content Language Extension = ny | same as TARGET | same as TARGET |  |
| 1152 Occitan | Replaced by the ISO 639-1 code oc. | — | 1030 [v] *Content Language Extension = oc | same as TARGET | same as TARGET |  |
| 1153 Ojibwe | Replaced by the ISO 639-1 code oj. | — | 1030 [v] *Content Language Extension = oj | same as TARGET | same as TARGET |  |
| 1154 Oromo | Replaced by the ISO 639-1 code om. | — | 1030 [v] *Content Language Extension = om | same as TARGET | same as TARGET |  |
| 1155 Oriya | Replaced by the ISO 639-1 code or. | — | 1030 [v] *Content Language Extension = or | same as TARGET | same as TARGET |  |
| 1156 Ossetian | Replaced by the ISO 639-1 code os. | — | 1030 [v] *Content Language Extension = os | same as TARGET | same as TARGET |  |
| 1157 Punjabi | Replaced by the ISO 639-1 code pa. | — | 1030 [v] *Content Language Extension = pa | same as TARGET | same as TARGET |  |
| 1158 Pali | Replaced by the ISO 639-1 code pi. | — | 1030 [v] *Content Language Extension = pi | same as TARGET | same as TARGET |  |
| 1159 Polish | Replaced by the ISO 639-1 code pl. | — | 1030 [v] *Content Language Extension = pl | same as TARGET | same as TARGET |  |
| 1160 Pashto | Replaced by the ISO 639-1 code ps. | — | 1030 [v] *Content Language Extension = ps | same as TARGET | same as TARGET |  |
| 1161 Portuguese | Replaced by the ISO 639-1 code pt. | — | 1030 [v] *Content Language Extension = pt | same as TARGET | same as TARGET |  |
| 1162 Quechua | Replaced by the ISO 639-1 code qu. | — | 1030 [v] *Content Language Extension = qu | same as TARGET | same as TARGET |  |
| 1163 Romansh | Replaced by the ISO 639-1 code rm. | — | 1030 [v] *Content Language Extension = rm | same as TARGET | same as TARGET |  |
| 1164 Kirundi | Replaced by the ISO 639-1 code rn. | — | 1030 [v] *Content Language Extension = rn | same as TARGET | same as TARGET |  |
| 1165 Romanian | Replaced by the ISO 639-1 code ro. | — | 1030 [v] *Content Language Extension = ro | same as TARGET | same as TARGET |  |
| 1166 Russian | Replaced by the ISO 639-1 code ru. | — | 1030 [v] *Content Language Extension = ru | same as TARGET | same as TARGET |  |
| 1167 Kinyarwanda | Replaced by the ISO 639-1 code rw. | — | 1030 [v] *Content Language Extension = rw | same as TARGET | same as TARGET |  |
| 1168 Sanskrit | Replaced by the ISO 639-1 code sa. | — | 1030 [v] *Content Language Extension = sa | same as TARGET | same as TARGET |  |
| 1169 Sardinian | Replaced by the ISO 639-1 code sc. | — | 1030 [v] *Content Language Extension = sc | same as TARGET | same as TARGET |  |
| 1170 Sindhi | Replaced by the ISO 639-1 code sd. | — | 1030 [v] *Content Language Extension = sd | same as TARGET | same as TARGET |  |
| 1171 Northern Sami | Replaced by the ISO 639-1 code se. | — | 1030 [v] *Content Language Extension = se | same as TARGET | same as TARGET |  |
| 1172 Sango | Replaced by the ISO 639-1 code sg. | — | 1030 [v] *Content Language Extension = sg | same as TARGET | same as TARGET |  |
| 1173 Sinhala | Replaced by the ISO 639-1 code si. | — | 1030 [v] *Content Language Extension = si | same as TARGET | same as TARGET |  |
| 1174 Slovak | Replaced by the ISO 639-1 code sk. | — | 1030 [v] *Content Language Extension = sk | same as TARGET | same as TARGET |  |
| 1175 Slovene | Replaced by the ISO 639-1 code sl. | — | 1030 [v] *Content Language Extension = sl | same as TARGET | same as TARGET |  |
| 1176 Samoan | Replaced by the ISO 639-1 code sm. | — | 1030 [v] *Content Language Extension = sm | same as TARGET | same as TARGET |  |
| 1177 Shona | Replaced by the ISO 639-1 code sn. | — | 1030 [v] *Content Language Extension = sn | same as TARGET | same as TARGET |  |
| 1178 Somali | Replaced by the ISO 639-1 code so. | — | 1030 [v] *Content Language Extension = so | same as TARGET | same as TARGET |  |
| 1179 Albanian | Replaced by the ISO 639-1 code sq. | — | 1030 [v] *Content Language Extension = sq | same as TARGET | same as TARGET |  |
| 1180 Serbian | Replaced by the ISO 639-1 code sr. | — | 1030 [v] *Content Language Extension = sr | same as TARGET | same as TARGET |  |
| 1181 Swati | Replaced by the ISO 639-1 code ss. | — | 1030 [v] *Content Language Extension = ss | same as TARGET | same as TARGET |  |
| 1182 Southern Sotho | Replaced by the ISO 639-1 code st. | — | 1030 [v] *Content Language Extension = st | same as TARGET | same as TARGET |  |
| 1183 Sundanese | Replaced by the ISO 639-1 code su. | — | 1030 [v] *Content Language Extension = su | same as TARGET | same as TARGET |  |
| 1184 Swedish | Replaced by the ISO 639-1 code sv. | — | 1030 [v] *Content Language Extension = sv | same as TARGET | same as TARGET |  |
| 1185 Swahili | Replaced by the ISO 639-1 code sw. | — | 1030 [v] *Content Language Extension = sw | same as TARGET | same as TARGET |  |
| 1186 Tamil | Replaced by the ISO 639-1 code ta. | — | 1030 [v] *Content Language Extension = ta | same as TARGET | same as TARGET |  |
| 1187 Telugu | Replaced by the ISO 639-1 code te. | — | 1030 [v] *Content Language Extension = te | same as TARGET | same as TARGET |  |
| 1188 Tajik | Replaced by the ISO 639-1 code tg. | — | 1030 [v] *Content Language Extension = tg | same as TARGET | same as TARGET |  |
| 1189 Thai | Replaced by the ISO 639-1 code th. | — | 1030 [v] *Content Language Extension = th | same as TARGET | same as TARGET |  |
| 1190 Tigrinya | Replaced by the ISO 639-1 code ti. | — | 1030 [v] *Content Language Extension = ti | same as TARGET | same as TARGET |  |
| 1191 Turkmen | Replaced by the ISO 639-1 code tk. | — | 1030 [v] *Content Language Extension = tk | same as TARGET | same as TARGET |  |
| 1192 Tagalog | Replaced by the ISO 639-1 code tl. | — | 1030 [v] *Content Language Extension = tl | same as TARGET | same as TARGET |  |
| 1193 Tswana | Replaced by the ISO 639-1 code tn. | — | 1030 [v] *Content Language Extension = tn | same as TARGET | same as TARGET |  |
| 1194 Tonga | Replaced by the ISO 639-1 code to. | — | 1030 [v] *Content Language Extension = to | same as TARGET | same as TARGET |  |
| 1195 Turkish | Replaced by the ISO 639-1 code tr. | — | 1030 [v] *Content Language Extension = tr | same as TARGET | same as TARGET |  |
| 1196 Tsonga | Replaced by the ISO 639-1 code ts. | — | 1030 [v] *Content Language Extension = ts | same as TARGET | same as TARGET |  |
| 1197 Tatar | Replaced by the ISO 639-1 code tt. | — | 1030 [v] *Content Language Extension = tt | same as TARGET | same as TARGET |  |
| 1198 Twi | Replaced by the ISO 639-1 code tw. | — | 1030 [v] *Content Language Extension = tw | same as TARGET | same as TARGET |  |
| 1199 Tahitian | Replaced by the ISO 639-1 code ty. | — | 1030 [v] *Content Language Extension = ty | same as TARGET | same as TARGET |  |
| 1200 Uyghur | Replaced by the ISO 639-1 code ug. | — | 1030 [v] *Content Language Extension = ug | same as TARGET | same as TARGET |  |
| 1201 Ukrainian | Replaced by the ISO 639-1 code uk. | — | 1030 [v] *Content Language Extension = uk | same as TARGET | same as TARGET |  |
| 1202 Urdu | Replaced by the ISO 639-1 code ur. | — | 1030 [v] *Content Language Extension = ur | same as TARGET | same as TARGET |  |
| 1203 Uzbek | Replaced by the ISO 639-1 code uz. | — | 1030 [v] *Content Language Extension = uz | same as TARGET | same as TARGET |  |
| 1204 Venda | Replaced by the ISO 639-1 code ve. | — | 1030 [v] *Content Language Extension = ve | same as TARGET | same as TARGET |  |
| 1205 Vietnamese | Replaced by the ISO 639-1 code vi. | — | 1030 [v] *Content Language Extension = vi | same as TARGET | same as TARGET |  |
| 1206 Volapuk | Replaced by the ISO 639-1 code vo. | — | 1030 [v] *Content Language Extension = vo | same as TARGET | same as TARGET |  |
| 1207 Walloon | Replaced by the ISO 639-1 code wa. | — | 1030 [v] *Content Language Extension = wa | same as TARGET | same as TARGET |  |
| 1208 Wolof | Replaced by the ISO 639-1 code wo. | — | 1030 [v] *Content Language Extension = wo | same as TARGET | same as TARGET |  |
| 1209 Xhosa | Replaced by the ISO 639-1 code xh. | — | 1030 [v] *Content Language Extension = xh | same as TARGET | same as TARGET |  |
| 1210 Yiddish | Replaced by the ISO 639-1 code yi. | — | 1030 [v] *Content Language Extension = yi | same as TARGET | same as TARGET |  |
| 1211 Yoruba | Replaced by the ISO 639-1 code yo. | — | 1030 [v] *Content Language Extension = yo | same as TARGET | same as TARGET |  |
| 1212 Zhuang | Replaced by the ISO 639-1 code za. | — | 1030 [v] *Content Language Extension = za | same as TARGET | same as TARGET |  |
| 1213 Chinese | Replaced by the ISO 639-1 code zh. | — | 1030 [v] *Content Language Extension = zh | same as TARGET | same as TARGET |  |
| 1214 Zulu | Replaced by the ISO 639-1 code zu. | — | 1030 [v] *Content Language Extension = zu | same as TARGET | same as TARGET |  |

</details>

## Content Source

<details><summary>4 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 1215[Parent1] Content Source |  | — | 1215[Parent1]* [v] Content Source | same as TARGET | same as TARGET |  |
| 1216 Professionally Produced |  | — | 1216 [v] Professionally Produced | same as TARGET | same as TARGET |  |
| 1217 User Generated |  | — | 1217 [v] User Generated | same as TARGET | same as TARGET |  |
| 1218 Aggregated/Curated |  | — | 1218 [v] Aggregated/Curated | same as TARGET | same as TARGET |  |

</details>

## Content Source Geo

<details><summary>262 codes (click to show)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| 1219[Parent1] Content Source Geo | Renamed '*Content Source Geo Extension' (3.0 vector: *Content Source Geo Extension). | — | 1219 [v] *Content Source Geo Extension | same as TARGET | same as TARGET |  |
| 1220[Parent2] Continent | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1221 Asia | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1222 Africa | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1223 North America | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1224 South America | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1225 Antarctica | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1226 Europe | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1227 Antarctica | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1228[Parent2] Country | Countries are now ISO 3166-1 alpha-3 codes. | — | 1219 [v] *Content Source Geo Extension (any country code) | same as TARGET | same as TARGET |  |
| 1229 Afghanistan | Replaced by the ISO 3166-1 alpha-3 code AFG. | — | 1219 [v] *Content Source Geo Extension = AFG | same as TARGET | same as TARGET |  |
| 1230 Aland Islands | Replaced by the ISO 3166-1 alpha-3 code ALA. | — | 1219 [v] *Content Source Geo Extension = ALA | same as TARGET | same as TARGET |  |
| 1231 Albania | Replaced by the ISO 3166-1 alpha-3 code ALB. | — | 1219 [v] *Content Source Geo Extension = ALB | same as TARGET | same as TARGET |  |
| 1232 Algeria | Replaced by the ISO 3166-1 alpha-3 code DZA. | — | 1219 [v] *Content Source Geo Extension = DZA | same as TARGET | same as TARGET |  |
| 1233 American Samoa | Replaced by the ISO 3166-1 alpha-3 code ASM. | — | 1219 [v] *Content Source Geo Extension = ASM | same as TARGET | same as TARGET |  |
| 1234 Andorra | Replaced by the ISO 3166-1 alpha-3 code AND. | — | 1219 [v] *Content Source Geo Extension = AND | same as TARGET | same as TARGET |  |
| 1235 Angola | Replaced by the ISO 3166-1 alpha-3 code AGO. | — | 1219 [v] *Content Source Geo Extension = AGO | same as TARGET | same as TARGET |  |
| 1236 Anguilla | Replaced by the ISO 3166-1 alpha-3 code AIA. | — | 1219 [v] *Content Source Geo Extension = AIA | same as TARGET | same as TARGET |  |
| 1237 Antarctica | Replaced by the ISO 3166-1 alpha-3 code ATA. | — | 1219 [v] *Content Source Geo Extension = ATA | same as TARGET | same as TARGET |  |
| 1238 Antigua and Barbuda | Replaced by the ISO 3166-1 alpha-3 code ATG. | — | 1219 [v] *Content Source Geo Extension = ATG | same as TARGET | same as TARGET |  |
| 1239 Argentina | Replaced by the ISO 3166-1 alpha-3 code ARG. | — | 1219 [v] *Content Source Geo Extension = ARG | same as TARGET | same as TARGET |  |
| 1240 Armenia | Replaced by the ISO 3166-1 alpha-3 code ARM. | — | 1219 [v] *Content Source Geo Extension = ARM | same as TARGET | same as TARGET |  |
| 1241 Aruba | Replaced by the ISO 3166-1 alpha-3 code ABW. | — | 1219 [v] *Content Source Geo Extension = ABW | same as TARGET | same as TARGET |  |
| 1242 Australia | Replaced by the ISO 3166-1 alpha-3 code AUS. | — | 1219 [v] *Content Source Geo Extension = AUS | same as TARGET | same as TARGET |  |
| 1243 Austria | Replaced by the ISO 3166-1 alpha-3 code AUT. | — | 1219 [v] *Content Source Geo Extension = AUT | same as TARGET | same as TARGET |  |
| 1244 Azerbaijan | Replaced by the ISO 3166-1 alpha-3 code AZE. | — | 1219 [v] *Content Source Geo Extension = AZE | same as TARGET | same as TARGET |  |
| 1245 Bahrain | Replaced by the ISO 3166-1 alpha-3 code BHR. | — | 1219 [v] *Content Source Geo Extension = BHR | same as TARGET | same as TARGET |  |
| 1246 Bangladesh | Replaced by the ISO 3166-1 alpha-3 code BGD. | — | 1219 [v] *Content Source Geo Extension = BGD | same as TARGET | same as TARGET |  |
| 1247 Barbados | Replaced by the ISO 3166-1 alpha-3 code BRB. | — | 1219 [v] *Content Source Geo Extension = BRB | same as TARGET | same as TARGET |  |
| 1248 Belarus | Replaced by the ISO 3166-1 alpha-3 code BLR. | — | 1219 [v] *Content Source Geo Extension = BLR | same as TARGET | same as TARGET |  |
| 1249 Belgium | Replaced by the ISO 3166-1 alpha-3 code BEL. | — | 1219 [v] *Content Source Geo Extension = BEL | same as TARGET | same as TARGET |  |
| 1250 Belize | Replaced by the ISO 3166-1 alpha-3 code BLZ. | — | 1219 [v] *Content Source Geo Extension = BLZ | same as TARGET | same as TARGET |  |
| 1251 Benin | Replaced by the ISO 3166-1 alpha-3 code BEN. | — | 1219 [v] *Content Source Geo Extension = BEN | same as TARGET | same as TARGET |  |
| 1252 Bermuda | Replaced by the ISO 3166-1 alpha-3 code BMU. | — | 1219 [v] *Content Source Geo Extension = BMU | same as TARGET | same as TARGET |  |
| 1253 Bhutan | Replaced by the ISO 3166-1 alpha-3 code BTN. | — | 1219 [v] *Content Source Geo Extension = BTN | same as TARGET | same as TARGET |  |
| 1254 Bolivarian Republic of Venezuela | Replaced by the ISO 3166-1 alpha-3 code VEN. | — | 1219 [v] *Content Source Geo Extension = VEN | same as TARGET | same as TARGET |  |
| 1255 Bolivia | Replaced by the ISO 3166-1 alpha-3 code BOL. | — | 1219 [v] *Content Source Geo Extension = BOL | same as TARGET | same as TARGET |  |
| 1256 Bonaire, Sint Eustatius and Saba | Replaced by the ISO 3166-1 alpha-3 code BES. | — | 1219 [v] *Content Source Geo Extension = BES | same as TARGET | same as TARGET |  |
| 1257 Bosnia and Herzegovina | Replaced by the ISO 3166-1 alpha-3 code BIH. | — | 1219 [v] *Content Source Geo Extension = BIH | same as TARGET | same as TARGET |  |
| 1258 Botswana | Replaced by the ISO 3166-1 alpha-3 code BWA. | — | 1219 [v] *Content Source Geo Extension = BWA | same as TARGET | same as TARGET |  |
| 1259 Bouvet Island | Replaced by the ISO 3166-1 alpha-3 code BVT. | — | 1219 [v] *Content Source Geo Extension = BVT | same as TARGET | same as TARGET |  |
| 1260 Brazil | Replaced by the ISO 3166-1 alpha-3 code BRA. | — | 1219 [v] *Content Source Geo Extension = BRA | same as TARGET | same as TARGET |  |
| 1261 British Virgin Islands | Replaced by the ISO 3166-1 alpha-3 code VGB. | — | 1219 [v] *Content Source Geo Extension = VGB | same as TARGET | same as TARGET |  |
| 1262 Brunei Darussalam | Replaced by the ISO 3166-1 alpha-3 code BRN. | — | 1219 [v] *Content Source Geo Extension = BRN | same as TARGET | same as TARGET |  |
| 1263 Bulgaria | Replaced by the ISO 3166-1 alpha-3 code BGR. | — | 1219 [v] *Content Source Geo Extension = BGR | same as TARGET | same as TARGET |  |
| 1264 Burkina Faso | Replaced by the ISO 3166-1 alpha-3 code BFA. | — | 1219 [v] *Content Source Geo Extension = BFA | same as TARGET | same as TARGET |  |
| 1265 Burundi | Replaced by the ISO 3166-1 alpha-3 code BDI. | — | 1219 [v] *Content Source Geo Extension = BDI | same as TARGET | same as TARGET |  |
| 1266 Cabo Verde | Replaced by the ISO 3166-1 alpha-3 code CPV. | — | 1219 [v] *Content Source Geo Extension = CPV | same as TARGET | same as TARGET |  |
| 1267 Cambodia | Replaced by the ISO 3166-1 alpha-3 code KHM. | — | 1219 [v] *Content Source Geo Extension = KHM | same as TARGET | same as TARGET |  |
| 1268 Cameroon | Replaced by the ISO 3166-1 alpha-3 code CMR. | — | 1219 [v] *Content Source Geo Extension = CMR | same as TARGET | same as TARGET |  |
| 1269 Canada | Replaced by the ISO 3166-1 alpha-3 code CAN. | — | 1219 [v] *Content Source Geo Extension = CAN | same as TARGET | same as TARGET |  |
| 1270 Chad | Replaced by the ISO 3166-1 alpha-3 code TCD. | — | 1219 [v] *Content Source Geo Extension = TCD | same as TARGET | same as TARGET |  |
| 1271 Chile | Replaced by the ISO 3166-1 alpha-3 code CHL. | — | 1219 [v] *Content Source Geo Extension = CHL | same as TARGET | same as TARGET |  |
| 1272 China | Replaced by the ISO 3166-1 alpha-3 code CHN. | — | 1219 [v] *Content Source Geo Extension = CHN | same as TARGET | same as TARGET |  |
| 1273 Christmas Island | Replaced by the ISO 3166-1 alpha-3 code CXR. | — | 1219 [v] *Content Source Geo Extension = CXR | same as TARGET | same as TARGET |  |
| 1274 Colombia | Replaced by the ISO 3166-1 alpha-3 code COL. | — | 1219 [v] *Content Source Geo Extension = COL | same as TARGET | same as TARGET |  |
| 1275 Costa Rica | Replaced by the ISO 3166-1 alpha-3 code CRI. | — | 1219 [v] *Content Source Geo Extension = CRI | same as TARGET | same as TARGET |  |
| 1276 Cote d'Ivoire | Replaced by the ISO 3166-1 alpha-3 code CIV. | — | 1219 [v] *Content Source Geo Extension = CIV | same as TARGET | same as TARGET |  |
| 1277 Croatia | Replaced by the ISO 3166-1 alpha-3 code HRV. | — | 1219 [v] *Content Source Geo Extension = HRV | same as TARGET | same as TARGET |  |
| 1278 Cuba | Replaced by the ISO 3166-1 alpha-3 code CUB. | — | 1219 [v] *Content Source Geo Extension = CUB | same as TARGET | same as TARGET |  |
| 1279 Curaçao | Replaced by the ISO 3166-1 alpha-3 code CUW. | — | 1219 [v] *Content Source Geo Extension = CUW | same as TARGET | same as TARGET |  |
| 1280 Cyprus | Replaced by the ISO 3166-1 alpha-3 code CYP. | — | 1219 [v] *Content Source Geo Extension = CYP | same as TARGET | same as TARGET |  |
| 1281 Czechia | Replaced by the ISO 3166-1 alpha-3 code CZE. | — | 1219 [v] *Content Source Geo Extension = CZE | same as TARGET | same as TARGET |  |
| 1282 Denmark | Replaced by the ISO 3166-1 alpha-3 code DNK. | — | 1219 [v] *Content Source Geo Extension = DNK | same as TARGET | same as TARGET |  |
| 1283 Djibouti | Replaced by the ISO 3166-1 alpha-3 code DJI. | — | 1219 [v] *Content Source Geo Extension = DJI | same as TARGET | same as TARGET |  |
| 1284 Dominica | Replaced by the ISO 3166-1 alpha-3 code DMA. | — | 1219 [v] *Content Source Geo Extension = DMA | same as TARGET | same as TARGET |  |
| 1285 Ecuador | Replaced by the ISO 3166-1 alpha-3 code ECU. | — | 1219 [v] *Content Source Geo Extension = ECU | same as TARGET | same as TARGET |  |
| 1286 Egypt | Replaced by the ISO 3166-1 alpha-3 code EGY. | — | 1219 [v] *Content Source Geo Extension = EGY | same as TARGET | same as TARGET |  |
| 1287 El Salvador | Replaced by the ISO 3166-1 alpha-3 code SLV. | — | 1219 [v] *Content Source Geo Extension = SLV | same as TARGET | same as TARGET |  |
| 1288 Equatorial Guinea | Replaced by the ISO 3166-1 alpha-3 code GNQ. | — | 1219 [v] *Content Source Geo Extension = GNQ | same as TARGET | same as TARGET |  |
| 1289 Eritrea | Replaced by the ISO 3166-1 alpha-3 code ERI. | — | 1219 [v] *Content Source Geo Extension = ERI | same as TARGET | same as TARGET |  |
| 1290 Estonia | Replaced by the ISO 3166-1 alpha-3 code EST. | — | 1219 [v] *Content Source Geo Extension = EST | same as TARGET | same as TARGET |  |
| 1291 Ethiopia | Replaced by the ISO 3166-1 alpha-3 code ETH. | — | 1219 [v] *Content Source Geo Extension = ETH | same as TARGET | same as TARGET |  |
| 1292 Federated States of Micronesia | Replaced by the ISO 3166-1 alpha-3 code FSM. | — | 1219 [v] *Content Source Geo Extension = FSM | same as TARGET | same as TARGET |  |
| 1293 Fiji | Replaced by the ISO 3166-1 alpha-3 code FJI. | — | 1219 [v] *Content Source Geo Extension = FJI | same as TARGET | same as TARGET |  |
| 1294 Finland | Replaced by the ISO 3166-1 alpha-3 code FIN. | — | 1219 [v] *Content Source Geo Extension = FIN | same as TARGET | same as TARGET |  |
| 1295 France | Replaced by the ISO 3166-1 alpha-3 code FRA. | — | 1219 [v] *Content Source Geo Extension = FRA | same as TARGET | same as TARGET |  |
| 1296 French Guiana | Replaced by the ISO 3166-1 alpha-3 code GUF. | — | 1219 [v] *Content Source Geo Extension = GUF | same as TARGET | same as TARGET |  |
| 1297 French Polynesia | Replaced by the ISO 3166-1 alpha-3 code PYF. | — | 1219 [v] *Content Source Geo Extension = PYF | same as TARGET | same as TARGET |  |
| 1298 Gabon | Replaced by the ISO 3166-1 alpha-3 code GAB. | — | 1219 [v] *Content Source Geo Extension = GAB | same as TARGET | same as TARGET |  |
| 1299 Georgia | Replaced by the ISO 3166-1 alpha-3 code GEO. | — | 1219 [v] *Content Source Geo Extension = GEO | same as TARGET | same as TARGET |  |
| 1300 Germany | Replaced by the ISO 3166-1 alpha-3 code DEU. | — | 1219 [v] *Content Source Geo Extension = DEU | same as TARGET | same as TARGET |  |
| 1301 Ghana | Replaced by the ISO 3166-1 alpha-3 code GHA. | — | 1219 [v] *Content Source Geo Extension = GHA | same as TARGET | same as TARGET |  |
| 1302 Gibraltar | Replaced by the ISO 3166-1 alpha-3 code GIB. | — | 1219 [v] *Content Source Geo Extension = GIB | same as TARGET | same as TARGET |  |
| 1303 Greece | Replaced by the ISO 3166-1 alpha-3 code GRC. | — | 1219 [v] *Content Source Geo Extension = GRC | same as TARGET | same as TARGET |  |
| 1304 Greenland | Replaced by the ISO 3166-1 alpha-3 code GRL. | — | 1219 [v] *Content Source Geo Extension = GRL | same as TARGET | same as TARGET |  |
| 1305 Grenada | Replaced by the ISO 3166-1 alpha-3 code GRD. | — | 1219 [v] *Content Source Geo Extension = GRD | same as TARGET | same as TARGET |  |
| 1306 Guadeloupe | Replaced by the ISO 3166-1 alpha-3 code GLP. | — | 1219 [v] *Content Source Geo Extension = GLP | same as TARGET | same as TARGET |  |
| 1307 Guam | Replaced by the ISO 3166-1 alpha-3 code GUM. | — | 1219 [v] *Content Source Geo Extension = GUM | same as TARGET | same as TARGET |  |
| 1308 Guatemala | Replaced by the ISO 3166-1 alpha-3 code GTM. | — | 1219 [v] *Content Source Geo Extension = GTM | same as TARGET | same as TARGET |  |
| 1309 Guernsey | Replaced by the ISO 3166-1 alpha-3 code GGY. | — | 1219 [v] *Content Source Geo Extension = GGY | same as TARGET | same as TARGET |  |
| 1310 Guinea | Replaced by the ISO 3166-1 alpha-3 code GIN. | — | 1219 [v] *Content Source Geo Extension = GIN | same as TARGET | same as TARGET |  |
| 1311 Guinea-Bissau | Replaced by the ISO 3166-1 alpha-3 code GNB. | — | 1219 [v] *Content Source Geo Extension = GNB | same as TARGET | same as TARGET |  |
| 1312 Guyana | Replaced by the ISO 3166-1 alpha-3 code GUY. | — | 1219 [v] *Content Source Geo Extension = GUY | same as TARGET | same as TARGET |  |
| 1313 Haiti | Replaced by the ISO 3166-1 alpha-3 code HTI. | — | 1219 [v] *Content Source Geo Extension = HTI | same as TARGET | same as TARGET |  |
| 1314 Heard Island and McDonald Islands | Replaced by the ISO 3166-1 alpha-3 code HMD. | — | 1219 [v] *Content Source Geo Extension = HMD | same as TARGET | same as TARGET |  |
| 1315 Honduras | Replaced by the ISO 3166-1 alpha-3 code HND. | — | 1219 [v] *Content Source Geo Extension = HND | same as TARGET | same as TARGET |  |
| 1316 Hong Kong | Replaced by the ISO 3166-1 alpha-3 code HKG. | — | 1219 [v] *Content Source Geo Extension = HKG | same as TARGET | same as TARGET |  |
| 1317 Hungary | Replaced by the ISO 3166-1 alpha-3 code HUN. | — | 1219 [v] *Content Source Geo Extension = HUN | same as TARGET | same as TARGET |  |
| 1318 Iceland | Replaced by the ISO 3166-1 alpha-3 code ISL. | — | 1219 [v] *Content Source Geo Extension = ISL | same as TARGET | same as TARGET |  |
| 1319 India | Replaced by the ISO 3166-1 alpha-3 code IND. | — | 1219 [v] *Content Source Geo Extension = IND | same as TARGET | same as TARGET |  |
| 1320 Indonesia | Replaced by the ISO 3166-1 alpha-3 code IDN. | — | 1219 [v] *Content Source Geo Extension = IDN | same as TARGET | same as TARGET |  |
| 1321 Iraq | Replaced by the ISO 3166-1 alpha-3 code IRQ. | — | 1219 [v] *Content Source Geo Extension = IRQ | same as TARGET | same as TARGET |  |
| 1322 Ireland | Replaced by the ISO 3166-1 alpha-3 code IRL. | — | 1219 [v] *Content Source Geo Extension = IRL | same as TARGET | same as TARGET |  |
| 1323 Islamic Republic of Iran | Replaced by the ISO 3166-1 alpha-3 code IRN. | — | 1219 [v] *Content Source Geo Extension = IRN | same as TARGET | same as TARGET |  |
| 1324 Isle of Man | Replaced by the ISO 3166-1 alpha-3 code IMN. | — | 1219 [v] *Content Source Geo Extension = IMN | same as TARGET | same as TARGET |  |
| 1325 Israel | Replaced by the ISO 3166-1 alpha-3 code ISR. | — | 1219 [v] *Content Source Geo Extension = ISR | same as TARGET | same as TARGET |  |
| 1326 Italy | Replaced by the ISO 3166-1 alpha-3 code ITA. | — | 1219 [v] *Content Source Geo Extension = ITA | same as TARGET | same as TARGET |  |
| 1327 Jamaica | Replaced by the ISO 3166-1 alpha-3 code JAM. | — | 1219 [v] *Content Source Geo Extension = JAM | same as TARGET | same as TARGET |  |
| 1328 Japan | Replaced by the ISO 3166-1 alpha-3 code JPN. | — | 1219 [v] *Content Source Geo Extension = JPN | same as TARGET | same as TARGET |  |
| 1329 Jersey | Replaced by the ISO 3166-1 alpha-3 code JEY. | — | 1219 [v] *Content Source Geo Extension = JEY | same as TARGET | same as TARGET |  |
| 1330 Jordan | Replaced by the ISO 3166-1 alpha-3 code JOR. | — | 1219 [v] *Content Source Geo Extension = JOR | same as TARGET | same as TARGET |  |
| 1331 Kazakhstan | Replaced by the ISO 3166-1 alpha-3 code KAZ. | — | 1219 [v] *Content Source Geo Extension = KAZ | same as TARGET | same as TARGET |  |
| 1332 Kenya | Replaced by the ISO 3166-1 alpha-3 code KEN. | — | 1219 [v] *Content Source Geo Extension = KEN | same as TARGET | same as TARGET |  |
| 1333 Kiribati | Replaced by the ISO 3166-1 alpha-3 code KIR. | — | 1219 [v] *Content Source Geo Extension = KIR | same as TARGET | same as TARGET |  |
| 1334 Kuwait | Replaced by the ISO 3166-1 alpha-3 code KWT. | — | 1219 [v] *Content Source Geo Extension = KWT | same as TARGET | same as TARGET |  |
| 1335 Kyrgyzstan | Replaced by the ISO 3166-1 alpha-3 code KGZ. | — | 1219 [v] *Content Source Geo Extension = KGZ | same as TARGET | same as TARGET |  |
| 1336 Latvia | Replaced by the ISO 3166-1 alpha-3 code LVA. | — | 1219 [v] *Content Source Geo Extension = LVA | same as TARGET | same as TARGET |  |
| 1337 Lebanon | Replaced by the ISO 3166-1 alpha-3 code LBN. | — | 1219 [v] *Content Source Geo Extension = LBN | same as TARGET | same as TARGET |  |
| 1338 Lesotho | Replaced by the ISO 3166-1 alpha-3 code LSO. | — | 1219 [v] *Content Source Geo Extension = LSO | same as TARGET | same as TARGET |  |
| 1339 Liberia | Replaced by the ISO 3166-1 alpha-3 code LBR. | — | 1219 [v] *Content Source Geo Extension = LBR | same as TARGET | same as TARGET |  |
| 1340 Libya | Replaced by the ISO 3166-1 alpha-3 code LBY. | — | 1219 [v] *Content Source Geo Extension = LBY | same as TARGET | same as TARGET |  |
| 1341 Liechtenstein | Replaced by the ISO 3166-1 alpha-3 code LIE. | — | 1219 [v] *Content Source Geo Extension = LIE | same as TARGET | same as TARGET |  |
| 1342 Lithuania | Replaced by the ISO 3166-1 alpha-3 code LTU. | — | 1219 [v] *Content Source Geo Extension = LTU | same as TARGET | same as TARGET |  |
| 1343 Luxembourg | Replaced by the ISO 3166-1 alpha-3 code LUX. | — | 1219 [v] *Content Source Geo Extension = LUX | same as TARGET | same as TARGET |  |
| 1344 Macao | Replaced by the ISO 3166-1 alpha-3 code MAC. | — | 1219 [v] *Content Source Geo Extension = MAC | same as TARGET | same as TARGET |  |
| 1345 Madagascar | Replaced by the ISO 3166-1 alpha-3 code MDG. | — | 1219 [v] *Content Source Geo Extension = MDG | same as TARGET | same as TARGET |  |
| 1346 Malawi | Replaced by the ISO 3166-1 alpha-3 code MWI. | — | 1219 [v] *Content Source Geo Extension = MWI | same as TARGET | same as TARGET |  |
| 1347 Malaysia | Replaced by the ISO 3166-1 alpha-3 code MYS. | — | 1219 [v] *Content Source Geo Extension = MYS | same as TARGET | same as TARGET |  |
| 1348 Maldives | Replaced by the ISO 3166-1 alpha-3 code MDV. | — | 1219 [v] *Content Source Geo Extension = MDV | same as TARGET | same as TARGET |  |
| 1349 Mali | Replaced by the ISO 3166-1 alpha-3 code MLI. | — | 1219 [v] *Content Source Geo Extension = MLI | same as TARGET | same as TARGET |  |
| 1350 Malta | Replaced by the ISO 3166-1 alpha-3 code MLT. | — | 1219 [v] *Content Source Geo Extension = MLT | same as TARGET | same as TARGET |  |
| 1351 Martinique | Replaced by the ISO 3166-1 alpha-3 code MTQ. | — | 1219 [v] *Content Source Geo Extension = MTQ | same as TARGET | same as TARGET |  |
| 1352 Mauritania | Replaced by the ISO 3166-1 alpha-3 code MRT. | — | 1219 [v] *Content Source Geo Extension = MRT | same as TARGET | same as TARGET |  |
| 1353 Mauritius | Replaced by the ISO 3166-1 alpha-3 code MUS. | — | 1219 [v] *Content Source Geo Extension = MUS | same as TARGET | same as TARGET |  |
| 1354 Mayotte | Replaced by the ISO 3166-1 alpha-3 code MYT. | — | 1219 [v] *Content Source Geo Extension = MYT | same as TARGET | same as TARGET |  |
| 1355 Mexico | Replaced by the ISO 3166-1 alpha-3 code MEX. | — | 1219 [v] *Content Source Geo Extension = MEX | same as TARGET | same as TARGET |  |
| 1356 Monaco | Replaced by the ISO 3166-1 alpha-3 code MCO. | — | 1219 [v] *Content Source Geo Extension = MCO | same as TARGET | same as TARGET |  |
| 1357 Mongolia | Replaced by the ISO 3166-1 alpha-3 code MNG. | — | 1219 [v] *Content Source Geo Extension = MNG | same as TARGET | same as TARGET |  |
| 1358 Montenegro | Replaced by the ISO 3166-1 alpha-3 code MNE. | — | 1219 [v] *Content Source Geo Extension = MNE | same as TARGET | same as TARGET |  |
| 1359 Montserrat | Replaced by the ISO 3166-1 alpha-3 code MSR. | — | 1219 [v] *Content Source Geo Extension = MSR | same as TARGET | same as TARGET |  |
| 1360 Morocco | Replaced by the ISO 3166-1 alpha-3 code MAR. | — | 1219 [v] *Content Source Geo Extension = MAR | same as TARGET | same as TARGET |  |
| 1361 Mozambique | Replaced by the ISO 3166-1 alpha-3 code MOZ. | — | 1219 [v] *Content Source Geo Extension = MOZ | same as TARGET | same as TARGET |  |
| 1362 Myanmar | Replaced by the ISO 3166-1 alpha-3 code MMR. | — | 1219 [v] *Content Source Geo Extension = MMR | same as TARGET | same as TARGET |  |
| 1363 Namibia | Replaced by the ISO 3166-1 alpha-3 code NAM. | — | 1219 [v] *Content Source Geo Extension = NAM | same as TARGET | same as TARGET |  |
| 1364 Nauru | Replaced by the ISO 3166-1 alpha-3 code NRU. | — | 1219 [v] *Content Source Geo Extension = NRU | same as TARGET | same as TARGET |  |
| 1365 Nepal | Replaced by the ISO 3166-1 alpha-3 code NPL. | — | 1219 [v] *Content Source Geo Extension = NPL | same as TARGET | same as TARGET |  |
| 1366 New Caledonia | Replaced by the ISO 3166-1 alpha-3 code NCL. | — | 1219 [v] *Content Source Geo Extension = NCL | same as TARGET | same as TARGET |  |
| 1367 New Zealand | Replaced by the ISO 3166-1 alpha-3 code NZL. | — | 1219 [v] *Content Source Geo Extension = NZL | same as TARGET | same as TARGET |  |
| 1368 Nicaragua | Replaced by the ISO 3166-1 alpha-3 code NIC. | — | 1219 [v] *Content Source Geo Extension = NIC | same as TARGET | same as TARGET |  |
| 1369 Nigeria | Replaced by the ISO 3166-1 alpha-3 code NGA. | — | 1219 [v] *Content Source Geo Extension = NGA | same as TARGET | same as TARGET |  |
| 1370 Niue | Replaced by the ISO 3166-1 alpha-3 code NIU. | — | 1219 [v] *Content Source Geo Extension = NIU | same as TARGET | same as TARGET |  |
| 1371 Norfolk Island | Replaced by the ISO 3166-1 alpha-3 code NFK. | — | 1219 [v] *Content Source Geo Extension = NFK | same as TARGET | same as TARGET |  |
| 1372 Norway | Replaced by the ISO 3166-1 alpha-3 code NOR. | — | 1219 [v] *Content Source Geo Extension = NOR | same as TARGET | same as TARGET |  |
| 1373 Oman | Replaced by the ISO 3166-1 alpha-3 code OMN. | — | 1219 [v] *Content Source Geo Extension = OMN | same as TARGET | same as TARGET |  |
| 1374 Pakistan | Replaced by the ISO 3166-1 alpha-3 code PAK. | — | 1219 [v] *Content Source Geo Extension = PAK | same as TARGET | same as TARGET |  |
| 1375 Palau | Replaced by the ISO 3166-1 alpha-3 code PLW. | — | 1219 [v] *Content Source Geo Extension = PLW | same as TARGET | same as TARGET |  |
| 1376 Panama | Replaced by the ISO 3166-1 alpha-3 code PAN. | — | 1219 [v] *Content Source Geo Extension = PAN | same as TARGET | same as TARGET |  |
| 1377 Papua New Guinea | Replaced by the ISO 3166-1 alpha-3 code PNG. | — | 1219 [v] *Content Source Geo Extension = PNG | same as TARGET | same as TARGET |  |
| 1378 Paraguay | Replaced by the ISO 3166-1 alpha-3 code PRY. | — | 1219 [v] *Content Source Geo Extension = PRY | same as TARGET | same as TARGET |  |
| 1379 Peru | Replaced by the ISO 3166-1 alpha-3 code PER. | — | 1219 [v] *Content Source Geo Extension = PER | same as TARGET | same as TARGET |  |
| 1380 Pitcairn | Replaced by the ISO 3166-1 alpha-3 code PCN. | — | 1219 [v] *Content Source Geo Extension = PCN | same as TARGET | same as TARGET |  |
| 1381 Poland | Replaced by the ISO 3166-1 alpha-3 code POL. | — | 1219 [v] *Content Source Geo Extension = POL | same as TARGET | same as TARGET |  |
| 1382 Portugal | Replaced by the ISO 3166-1 alpha-3 code PRT. | — | 1219 [v] *Content Source Geo Extension = PRT | same as TARGET | same as TARGET |  |
| 1383 Puerto Rico | Replaced by the ISO 3166-1 alpha-3 code PRI. | — | 1219 [v] *Content Source Geo Extension = PRI | same as TARGET | same as TARGET |  |
| 1384 Qatar | Replaced by the ISO 3166-1 alpha-3 code QAT. | — | 1219 [v] *Content Source Geo Extension = QAT | same as TARGET | same as TARGET |  |
| 1385 Reunion | Replaced by the ISO 3166-1 alpha-3 code REU. | — | 1219 [v] *Content Source Geo Extension = REU | same as TARGET | same as TARGET |  |
| 1386 Romania | Replaced by the ISO 3166-1 alpha-3 code ROU. | — | 1219 [v] *Content Source Geo Extension = ROU | same as TARGET | same as TARGET |  |
| 1387 Rwanda | Replaced by the ISO 3166-1 alpha-3 code RWA. | — | 1219 [v] *Content Source Geo Extension = RWA | same as TARGET | same as TARGET |  |
| 1388 Saint Barthelemy | Replaced by the ISO 3166-1 alpha-3 code BLM. | — | 1219 [v] *Content Source Geo Extension = BLM | same as TARGET | same as TARGET |  |
| 1389 Saint Helena, Ascension and Tristan da Cunha | Replaced by the ISO 3166-1 alpha-3 code SHN. | — | 1219 [v] *Content Source Geo Extension = SHN | same as TARGET | same as TARGET |  |
| 1390 Saint Kitts and Nevis | Replaced by the ISO 3166-1 alpha-3 code KNA. | — | 1219 [v] *Content Source Geo Extension = KNA | same as TARGET | same as TARGET |  |
| 1391 Saint Lucia | Replaced by the ISO 3166-1 alpha-3 code LCA. | — | 1219 [v] *Content Source Geo Extension = LCA | same as TARGET | same as TARGET |  |
| 1392 Saint Martin | Replaced by the ISO 3166-1 alpha-3 code MAF. | — | 1219 [v] *Content Source Geo Extension = MAF | same as TARGET | same as TARGET |  |
| 1393 Saint Pierre and Miquelon | Replaced by the ISO 3166-1 alpha-3 code SPM. | — | 1219 [v] *Content Source Geo Extension = SPM | same as TARGET | same as TARGET |  |
| 1394 Saint Vincent and the Grenadines | Replaced by the ISO 3166-1 alpha-3 code VCT. | — | 1219 [v] *Content Source Geo Extension = VCT | same as TARGET | same as TARGET |  |
| 1395 Samoa | Replaced by the ISO 3166-1 alpha-3 code WSM. | — | 1219 [v] *Content Source Geo Extension = WSM | same as TARGET | same as TARGET |  |
| 1396 San Marino | Replaced by the ISO 3166-1 alpha-3 code SMR. | — | 1219 [v] *Content Source Geo Extension = SMR | same as TARGET | same as TARGET |  |
| 1397 Sao Tome and Principe | Replaced by the ISO 3166-1 alpha-3 code STP. | — | 1219 [v] *Content Source Geo Extension = STP | same as TARGET | same as TARGET |  |
| 1398 Saudi Arabia | Replaced by the ISO 3166-1 alpha-3 code SAU. | — | 1219 [v] *Content Source Geo Extension = SAU | same as TARGET | same as TARGET |  |
| 1399 Senegal | Replaced by the ISO 3166-1 alpha-3 code SEN. | — | 1219 [v] *Content Source Geo Extension = SEN | same as TARGET | same as TARGET |  |
| 1400 Serbia | Replaced by the ISO 3166-1 alpha-3 code SRB. | — | 1219 [v] *Content Source Geo Extension = SRB | same as TARGET | same as TARGET |  |
| 1401 Seychelles | Replaced by the ISO 3166-1 alpha-3 code SYC. | — | 1219 [v] *Content Source Geo Extension = SYC | same as TARGET | same as TARGET |  |
| 1402 Sierra Leone | Replaced by the ISO 3166-1 alpha-3 code SLE. | — | 1219 [v] *Content Source Geo Extension = SLE | same as TARGET | same as TARGET |  |
| 1403 Singapore | Replaced by the ISO 3166-1 alpha-3 code SGP. | — | 1219 [v] *Content Source Geo Extension = SGP | same as TARGET | same as TARGET |  |
| 1404 Sint Maarten | Replaced by the ISO 3166-1 alpha-3 code SXM. | — | 1219 [v] *Content Source Geo Extension = SXM | same as TARGET | same as TARGET |  |
| 1405 Slovakia | Replaced by the ISO 3166-1 alpha-3 code SVK. | — | 1219 [v] *Content Source Geo Extension = SVK | same as TARGET | same as TARGET |  |
| 1406 Slovenia | Replaced by the ISO 3166-1 alpha-3 code SVN. | — | 1219 [v] *Content Source Geo Extension = SVN | same as TARGET | same as TARGET |  |
| 1407 Solomon Islands | Replaced by the ISO 3166-1 alpha-3 code SLB. | — | 1219 [v] *Content Source Geo Extension = SLB | same as TARGET | same as TARGET |  |
| 1408 Somalia | Replaced by the ISO 3166-1 alpha-3 code SOM. | — | 1219 [v] *Content Source Geo Extension = SOM | same as TARGET | same as TARGET |  |
| 1409 South Africa | Replaced by the ISO 3166-1 alpha-3 code ZAF. | — | 1219 [v] *Content Source Geo Extension = ZAF | same as TARGET | same as TARGET |  |
| 1410 South Georgia and the South Sandwich Islands | Replaced by the ISO 3166-1 alpha-3 code SGS. | — | 1219 [v] *Content Source Geo Extension = SGS | same as TARGET | same as TARGET |  |
| 1411 South Sudan | Replaced by the ISO 3166-1 alpha-3 code SSD. | — | 1219 [v] *Content Source Geo Extension = SSD | same as TARGET | same as TARGET |  |
| 1412 Spain | Replaced by the ISO 3166-1 alpha-3 code ESP. | — | 1219 [v] *Content Source Geo Extension = ESP | same as TARGET | same as TARGET |  |
| 1413 Sri Lanka | Replaced by the ISO 3166-1 alpha-3 code LKA. | — | 1219 [v] *Content Source Geo Extension = LKA | same as TARGET | same as TARGET |  |
| 1414 State of Palestine | Replaced by the ISO 3166-1 alpha-3 code PSE. | — | 1219 [v] *Content Source Geo Extension = PSE | same as TARGET | same as TARGET |  |
| 1415 Suriname | Replaced by the ISO 3166-1 alpha-3 code SUR. | — | 1219 [v] *Content Source Geo Extension = SUR | same as TARGET | same as TARGET |  |
| 1416 Svalbard and Jan Mayen | Replaced by the ISO 3166-1 alpha-3 code SJM. | — | 1219 [v] *Content Source Geo Extension = SJM | same as TARGET | same as TARGET |  |
| 1417 Swaziland | Replaced by the ISO 3166-1 alpha-3 code SWZ. | — | 1219 [v] *Content Source Geo Extension = SWZ | same as TARGET | same as TARGET |  |
| 1418 Sweden | Replaced by the ISO 3166-1 alpha-3 code SWE. | — | 1219 [v] *Content Source Geo Extension = SWE | same as TARGET | same as TARGET |  |
| 1419 Switzerland | Replaced by the ISO 3166-1 alpha-3 code CHE. | — | 1219 [v] *Content Source Geo Extension = CHE | same as TARGET | same as TARGET |  |
| 1420 Syrian Arab Republic | Replaced by the ISO 3166-1 alpha-3 code SYR. | — | 1219 [v] *Content Source Geo Extension = SYR | same as TARGET | same as TARGET |  |
| 1421 Taiwan (Province of China) | Replaced by the ISO 3166-1 alpha-3 code TWN. | — | 1219 [v] *Content Source Geo Extension = TWN | same as TARGET | same as TARGET |  |
| 1422 Tajikistan | Replaced by the ISO 3166-1 alpha-3 code TJK. | — | 1219 [v] *Content Source Geo Extension = TJK | same as TARGET | same as TARGET |  |
| 1423 Thailand | Replaced by the ISO 3166-1 alpha-3 code THA. | — | 1219 [v] *Content Source Geo Extension = THA | same as TARGET | same as TARGET |  |
| 1424 The Bahamas | Replaced by the ISO 3166-1 alpha-3 code BHS. | — | 1219 [v] *Content Source Geo Extension = BHS | same as TARGET | same as TARGET |  |
| 1425 The British Indian Ocean Territory | Replaced by the ISO 3166-1 alpha-3 code IOT. | — | 1219 [v] *Content Source Geo Extension = IOT | same as TARGET | same as TARGET |  |
| 1426 The Cayman Islands | Replaced by the ISO 3166-1 alpha-3 code CYM. | — | 1219 [v] *Content Source Geo Extension = CYM | same as TARGET | same as TARGET |  |
| 1427 The Central African Republic | Replaced by the ISO 3166-1 alpha-3 code CAF. | — | 1219 [v] *Content Source Geo Extension = CAF | same as TARGET | same as TARGET |  |
| 1428 The Cocos Islands | Replaced by the ISO 3166-1 alpha-3 code CCK. | — | 1219 [v] *Content Source Geo Extension = CCK | same as TARGET | same as TARGET |  |
| 1429 The Comoros | Replaced by the ISO 3166-1 alpha-3 code COM. | — | 1219 [v] *Content Source Geo Extension = COM | same as TARGET | same as TARGET |  |
| 1430 The Congo | Replaced by the ISO 3166-1 alpha-3 code COG. | — | 1219 [v] *Content Source Geo Extension = COG | same as TARGET | same as TARGET |  |
| 1431 The Cook Islands | Replaced by the ISO 3166-1 alpha-3 code COK. | — | 1219 [v] *Content Source Geo Extension = COK | same as TARGET | same as TARGET |  |
| 1432 The Democratic People's Republic of Korea | Replaced by the ISO 3166-1 alpha-3 code PRK. | — | 1219 [v] *Content Source Geo Extension = PRK | same as TARGET | same as TARGET |  |
| 1433 the Democratic Republic of the Congo | Replaced by the ISO 3166-1 alpha-3 code COD. | — | 1219 [v] *Content Source Geo Extension = COD | same as TARGET | same as TARGET |  |
| 1434 The Dominican Republic | Replaced by the ISO 3166-1 alpha-3 code DOM. | — | 1219 [v] *Content Source Geo Extension = DOM | same as TARGET | same as TARGET |  |
| 1435 The Falkland Islands | Replaced by the ISO 3166-1 alpha-3 code FLK. | — | 1219 [v] *Content Source Geo Extension = FLK | same as TARGET | same as TARGET |  |
| 1436 The Faroe Islands | Replaced by the ISO 3166-1 alpha-3 code FRO. | — | 1219 [v] *Content Source Geo Extension = FRO | same as TARGET | same as TARGET |  |
| 1437 The former Yugoslav Republic of Macedonia | Replaced by the ISO 3166-1 alpha-3 code MKD. | — | 1219 [v] *Content Source Geo Extension = MKD | same as TARGET | same as TARGET |  |
| 1438 The French Southern Territories | Replaced by the ISO 3166-1 alpha-3 code ATF. | — | 1219 [v] *Content Source Geo Extension = ATF | same as TARGET | same as TARGET |  |
| 1439 The Gambia | Replaced by the ISO 3166-1 alpha-3 code GMB. | — | 1219 [v] *Content Source Geo Extension = GMB | same as TARGET | same as TARGET |  |
| 1440 The Holy See | Replaced by the ISO 3166-1 alpha-3 code VAT. | — | 1219 [v] *Content Source Geo Extension = VAT | same as TARGET | same as TARGET |  |
| 1441 The Lao People's Democratic Republic | Replaced by the ISO 3166-1 alpha-3 code LAO. | — | 1219 [v] *Content Source Geo Extension = LAO | same as TARGET | same as TARGET |  |
| 1442 The Marshall Islands | Replaced by the ISO 3166-1 alpha-3 code MHL. | — | 1219 [v] *Content Source Geo Extension = MHL | same as TARGET | same as TARGET |  |
| 1443 The Netherlands | Replaced by the ISO 3166-1 alpha-3 code NLD. | — | 1219 [v] *Content Source Geo Extension = NLD | same as TARGET | same as TARGET |  |
| 1444 The Niger | Replaced by the ISO 3166-1 alpha-3 code NER. | — | 1219 [v] *Content Source Geo Extension = NER | same as TARGET | same as TARGET |  |
| 1445 The Northern Mariana Islands | Replaced by the ISO 3166-1 alpha-3 code MNP. | — | 1219 [v] *Content Source Geo Extension = MNP | same as TARGET | same as TARGET |  |
| 1446 The Philippines | Replaced by the ISO 3166-1 alpha-3 code PHL. | — | 1219 [v] *Content Source Geo Extension = PHL | same as TARGET | same as TARGET |  |
| 1447 The Republic of Korea | Replaced by the ISO 3166-1 alpha-3 code KOR. | — | 1219 [v] *Content Source Geo Extension = KOR | same as TARGET | same as TARGET |  |
| 1448 The Republic of Moldova | Replaced by the ISO 3166-1 alpha-3 code MDA. | — | 1219 [v] *Content Source Geo Extension = MDA | same as TARGET | same as TARGET |  |
| 1449 The Russian Federation | Replaced by the ISO 3166-1 alpha-3 code RUS. | — | 1219 [v] *Content Source Geo Extension = RUS | same as TARGET | same as TARGET |  |
| 1450 The Sudan | Replaced by the ISO 3166-1 alpha-3 code SDN. | — | 1219 [v] *Content Source Geo Extension = SDN | same as TARGET | same as TARGET |  |
| 1451 The Turks and Caicos Islands | Replaced by the ISO 3166-1 alpha-3 code TCA. | — | 1219 [v] *Content Source Geo Extension = TCA | same as TARGET | same as TARGET |  |
| 1452 The United Arab Emirates | Replaced by the ISO 3166-1 alpha-3 code ARE. | — | 1219 [v] *Content Source Geo Extension = ARE | same as TARGET | same as TARGET |  |
| 1453 The United Kingdom of Great Britain and Northern Ireland | Replaced by the ISO 3166-1 alpha-3 code GBR. | — | 1219 [v] *Content Source Geo Extension = GBR | same as TARGET | same as TARGET |  |
| 1454 The United States Minor Outlying Islands | Replaced by the ISO 3166-1 alpha-3 code UMI. | — | 1219 [v] *Content Source Geo Extension = UMI | same as TARGET | same as TARGET |  |
| 1455 The United States of America | Replaced by the ISO 3166-1 alpha-3 code USA. | — | 1219 [v] *Content Source Geo Extension = USA | same as TARGET | same as TARGET |  |
| 1456 Timor-Leste | Replaced by the ISO 3166-1 alpha-3 code TLS. | — | 1219 [v] *Content Source Geo Extension = TLS | same as TARGET | same as TARGET |  |
| 1457 Togo | Replaced by the ISO 3166-1 alpha-3 code TGO. | — | 1219 [v] *Content Source Geo Extension = TGO | same as TARGET | same as TARGET |  |
| 1458 Tokelau | Replaced by the ISO 3166-1 alpha-3 code TKL. | — | 1219 [v] *Content Source Geo Extension = TKL | same as TARGET | same as TARGET |  |
| 1459 Tonga | Replaced by the ISO 3166-1 alpha-3 code TON. | — | 1219 [v] *Content Source Geo Extension = TON | same as TARGET | same as TARGET |  |
| 1460 Trinidad and Tobago | Replaced by the ISO 3166-1 alpha-3 code TTO. | — | 1219 [v] *Content Source Geo Extension = TTO | same as TARGET | same as TARGET |  |
| 1461 Tunisia | Replaced by the ISO 3166-1 alpha-3 code TUN. | — | 1219 [v] *Content Source Geo Extension = TUN | same as TARGET | same as TARGET |  |
| 1462 Turkey | Replaced by the ISO 3166-1 alpha-3 code TUR. | — | 1219 [v] *Content Source Geo Extension = TUR | same as TARGET | same as TARGET |  |
| 1463 Turkmenistan | Replaced by the ISO 3166-1 alpha-3 code TKM. | — | 1219 [v] *Content Source Geo Extension = TKM | same as TARGET | same as TARGET |  |
| 1464 Tuvalu | Replaced by the ISO 3166-1 alpha-3 code TUV. | — | 1219 [v] *Content Source Geo Extension = TUV | same as TARGET | same as TARGET |  |
| 1465 U.S. Virgin Islands | Replaced by the ISO 3166-1 alpha-3 code VIR. | — | 1219 [v] *Content Source Geo Extension = VIR | same as TARGET | same as TARGET |  |
| 1466 Uganda | Replaced by the ISO 3166-1 alpha-3 code UGA. | — | 1219 [v] *Content Source Geo Extension = UGA | same as TARGET | same as TARGET |  |
| 1467 Ukraine | Replaced by the ISO 3166-1 alpha-3 code UKR. | — | 1219 [v] *Content Source Geo Extension = UKR | same as TARGET | same as TARGET |  |
| 1468 United Republic of Tanzania | Replaced by the ISO 3166-1 alpha-3 code TZA. | — | 1219 [v] *Content Source Geo Extension = TZA | same as TARGET | same as TARGET |  |
| 1469 Uruguay | Replaced by the ISO 3166-1 alpha-3 code URY. | — | 1219 [v] *Content Source Geo Extension = URY | same as TARGET | same as TARGET |  |
| 1470 Uzbekistan | Replaced by the ISO 3166-1 alpha-3 code UZB. | — | 1219 [v] *Content Source Geo Extension = UZB | same as TARGET | same as TARGET |  |
| 1471 Vanuatu | Replaced by the ISO 3166-1 alpha-3 code VUT. | — | 1219 [v] *Content Source Geo Extension = VUT | same as TARGET | same as TARGET |  |
| 1472 Vietnam | Replaced by the ISO 3166-1 alpha-3 code VNM. | — | 1219 [v] *Content Source Geo Extension = VNM | same as TARGET | same as TARGET |  |
| 1473 Wallis and Futuna | Replaced by the ISO 3166-1 alpha-3 code WLF. | — | 1219 [v] *Content Source Geo Extension = WLF | same as TARGET | same as TARGET |  |
| 1474 Western Sahara | Replaced by the ISO 3166-1 alpha-3 code ESH. | — | 1219 [v] *Content Source Geo Extension = ESH | same as TARGET | same as TARGET |  |
| 1475 Yemen | Replaced by the ISO 3166-1 alpha-3 code YEM. | — | 1219 [v] *Content Source Geo Extension = YEM | same as TARGET | same as TARGET |  |
| 1476 Zambia | Replaced by the ISO 3166-1 alpha-3 code ZMB. | — | 1219 [v] *Content Source Geo Extension = ZMB | same as TARGET | same as TARGET |  |
| 1477 Zimbabwe | Replaced by the ISO 3166-1 alpha-3 code ZWE. | — | 1219 [v] *Content Source Geo Extension = ZWE | same as TARGET | same as TARGET |  |
| 1478 Region/State | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1479 Metro | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |
| 1480 City | No equivalent: the 3.0 Content Source Geo Extension (1219) covers ISO 3166-1 countries only. | — | (none) | (none) | (none) |  |

</details>

## Brand Suitability and Risk

<details><summary>5 codes (no topic changes listed)</summary>

| 2.2 | Change in 3.1 | IAB MAPPER proposal | 3.1 TARGET | 3.1 AVOID-PRE | 3.1 AVOID-POST | Comment |
|---|---|---|---|---|---|---|
| MRkz4Q[Parent1] Brand Suitability and Risk |  | — | MRkz4Q[Parent1]* [v] Brand Suitability and Risk | same as TARGET | same as TARGET |  |
| bsr001 Floor |  | — | bsr001 [v] Floor | same as TARGET | same as TARGET |  |
| bsr002 High Risk |  | — | bsr002 [v] High Risk | same as TARGET | same as TARGET |  |
| bsr003 Medium Risk |  | — | bsr003 [v] Medium Risk | same as TARGET | same as TARGET |  |
| bsr004 Low Risk |  | — | bsr004 [v] Low Risk | same as TARGET | same as TARGET |  |

</details>


# 3.1 codes that are not in 2.2

These codes are new in 3.1 (or in the 3.0 vectors). No 2.2 code has the same id, although some appear above as the mapping of a 2.2 code.

## 3.1 topics

| 3.1 code | Path |
|---|---|
| 80DV8O Communication | Communication |
| JLBCU7[Parent1] Entertainment | Entertainment |
| 8VZQHL[Parent1] Events | Events |
| SPSHQ5[Parent1] Genres | Genres |
| VKIV56 Nature | Genres > Nature |
| EZWB7V History | Genres > History |
| TIFQA5 Lifestyle | Genres > Lifestyle |
| A0AH3G Talk Show | Genres > Talk Show |
| KHPC5A True Crime | Genres > True Crime |
| KHPC6A Western | Genres > Western |
| 700 Thriller | Genres > Thriller |
| 1KXCLD[Parent1] Holidays | Holidays |
| 8YPBBL Civic affairs | Politics > Civic affairs |
| W3CW2J Productivity | Technology & Computing > Computing > Computer Software and Applications > Productivity |
| WQC6HR Maps & Navigation | Technology & Computing > Computing > Computer Software and Applications > Maps & Navigation |
| MQ2XML Adult Video Games | Video Gaming > Video Game Genres > Adult Video Games |
| ZJG29S Casino and Gambling Video Games | Video Gaming > Video Game Genres > Casino and Gambling Video Games |
| VWGKS7 Family Video Games | Video Gaming > Video Game Genres > Family Video Games |
| II436J Horror Video Games | Video Gaming > Video Game Genres > Horror Video Games |
| VK7KD0 Racing Video Games | Video Gaming > Video Game Genres > Racing Video Games |

## 3.0 vectors

| 3.0 vector code | Path |
|---|---|
| 092QD4 [v] General | Content Environment > General |
| 5S2VRK[Parent2] [v] Informational | Content Purpose > Informational |
| BEZLLC [v] Opinion & Op-Ed | Content Purpose > Informational > Opinions & Op-Eds |
| REJJOG [v] Podcast | Content Form Factor > Audio > Podcast |
| 7OCXIZ [v] Radio | Content Form Factor > Audio > Radio |
| MJDJZY [v] Event | Content Form Factor > Audio > Event |
| C2UKBG[Parent3] [v] Show | Content Form Factor > Video > Show |
| 3927X6 [v] Episodic Show | Content Form Factor > Video > Show > Episodic Show |
| Y2MK22 [v] Event | Content Form Factor > Video > Event |
| O3EQZQ [v] Clip | Content Form Factor > Video > Clip |
| 20L2OV [v] Movie | Content Form Factor > Video > Movie |
