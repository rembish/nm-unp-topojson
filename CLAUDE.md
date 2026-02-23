# nm-unp-topojson — NomadMania UN+ World Map

## Goal

Build a public-domain TopoJSON world map with **265 polygons** matching the
[NomadMania UN+ (UNP)](https://nomadmania.com) destination list. The region list
is sourced from the Excel export of a NomadMania profile page
(`UNP regions - Alex Rembish 2026-02-23.xlsx`). The `Visited` column is
irrelevant — we only care about the **Region name** column as the static UNP list.

Sister project of `tcc-topojson` (330 TCC destinations). Architecture is identical;
read that repo's CLAUDE.md for full pipeline rationale. Key differences from TCC:

- 265 regions instead of 330
- Property key is `unp_index` (1–265, alphabetical order from xlsx), not `tcc_index`
- No transcontinental splits: Russia, Turkey, Egypt are single features
- No Antarctic claim wedges: Antarctica = single ATA polygon from Natural Earth
- No `boundary.py` (Trubetskoy line not needed)
- Output: `unp-265.json` + `unp-265-markers.json`
- Package: `nm-unp-topojson`

---

## Source Data

Same sources as tcc-topojson:

| Source | License | Use |
|--------|---------|-----|
| Natural Earth 10m admin_0_map_subunits | Public domain | Countries + UK subdivisions |
| Natural Earth 10m admin_0_map_units | Public domain | Territories not in subunits |
| Natural Earth 10m admin_1_states_provinces | Public domain | Sub-national splits |
| Natural Earth 10m admin_0_breakaway_disputed_areas | Public domain | Abkhazia, N. Cyprus, etc. |

**Do NOT use GADM** — non-redistributable license.

---

## All 265 Regions — Extraction Strategy Reference

### Strategy key
- `direct` — filter admin_0_map_units/subunits by `adm0_a3` (most regions)
- `subunit` — filter admin_0_map_subunits by `su_a3` (UK nations, Gibraltar)
- `admin1` — dissolve admin_1 provinces matching `adm0_a3` + `admin1` name list
- `disputed` — extract from breakaway_disputed_areas by name
- `island_bbox` — extract polygon rings from parent MultiPolygon by bounding box
- `point` — generate Point feature at `lat`/`lon` (too small for polygon)
- `group_remainder` — parent country minus already-built features (second pass)

### First pass (all except group_remainder)

| # | Name | Strategy | Notes |
|---|------|----------|-------|
| 1 | Abkhazia | `disputed` | BRK_NAME = "Abkhazia" |
| 2 | Afghanistan | `direct` | ADM0_A3=AFG |
| 3 | Aland Islands | `admin1` | adm0_a3=FIN, name="Aland" |
| 4 | Albania | `direct` | ADM0_A3=ALB |
| 5 | Algeria | `direct` | ADM0_A3=DZA |
| 6 | American Samoa | `direct` | ADM0_A3=ASA |
| 7 | Andorra | `direct` | ADM0_A3=AND |
| 8 | Angola | `direct` | ADM0_A3=AGO |
| 9 | Anguilla | `direct` | ADM0_A3=AIA |
| 10 | Antarctica - International | `direct` | ADM0_A3=ATA (full continent polygon) |
| 11 | Antigua and Barbuda | `direct` | ADM0_A3=ATG |
| 12 | Argentina | `direct` | ADM0_A3=ARG |
| 13 | Armenia | `direct` | ADM0_A3=ARM |
| 14 | Aruba | `direct` | ADM0_A3=ABW |
| 15 | Ascension | `island_bbox` | parent_adm0_a3=SHN, bbox=(-15,-8.5,-13,-7) |
| 16 | Australia | `direct` | ADM0_A3=AUS |
| 17 | Austria | `direct` | ADM0_A3=AUT |
| 18 | Azerbaijan | `direct` | ADM0_A3=AZE |
| 19 | Bahamas | `direct` | ADM0_A3=BHS |
| 20 | Bahrain | `direct` | ADM0_A3=BHR |
| 21 | Bangladesh | `direct` | ADM0_A3=BGD |
| 22 | Barbados | `direct` | ADM0_A3=BRB |
| 23 | Belarus | `direct` | ADM0_A3=BLR |
| 24 | Belgium | `direct` | ADM0_A3=BEL |
| 25 | Belize | `direct` | ADM0_A3=BLZ |
| 26 | Benin | `direct` | ADM0_A3=BEN |
| 27 | Bermuda | `direct` | ADM0_A3=BMU |
| 28 | Bhutan | `direct` | ADM0_A3=BTN |
| 29 | Bolivia | `direct` | ADM0_A3=BOL |
| 30 | Bonaire | `island_bbox` | parent_adm0_a3=BES, bbox=(-68.6,11.9,-67.8,12.6) |
| 31 | Bosnia - Srpska | `admin1` | adm0_a3=BIH, name="Republika Srpska" |
| 33 | Botswana | `direct` | ADM0_A3=BWA |
| 34 | Brazil | `direct` | ADM0_A3=BRA |
| 35 | British Virgin Islands | `direct` | ADM0_A3=VGB |
| 36 | Brunei | `direct` | ADM0_A3=BRN |
| 37 | Bulgaria | `direct` | ADM0_A3=BGR |
| 38 | Burkina Faso | `direct` | ADM0_A3=BFA |
| 39 | Burundi | `direct` | ADM0_A3=BDI |
| 40 | Cabo Verde | `direct` | ADM0_A3=CPV |
| 41 | Cambodia | `direct` | ADM0_A3=KHM |
| 42 | Cameroon | `direct` | ADM0_A3=CMR |
| 43 | Canada | `direct` | ADM0_A3=CAN |
| 44 | Cayman Islands | `direct` | ADM0_A3=CYM |
| 45 | Central African Republic | `direct` | ADM0_A3=CAF |
| 46 | Chad | `direct` | ADM0_A3=TCD |
| 47 | Chechen Republic | `admin1` | adm0_a3=RUS, name="Chechnya" (NE name) |
| 48 | Chile | `direct` | ADM0_A3=CHL |
| 49 | China | `direct` | ADM0_A3=CHN (Tibet separate) |
| 50 | Christmas Island | `direct` | ADM0_A3=CXR |
| 51 | Cocos (Keeling) Islands | `direct` | ADM0_A3=CCK |
| 52 | Colombia | `direct` | ADM0_A3=COL |
| 53 | Comoros | `direct` | ADM0_A3=COM |
| 54 | Congo, Republic of | `direct` | ADM0_A3=COG |
| 55 | Cook Islands | `direct` | ADM0_A3=COK |
| 56 | Costa Rica | `direct` | ADM0_A3=CRI |
| 57 | Côte d'Ivoire | `direct` | ADM0_A3=CIV |
| 58 | Crimea | `admin1` | adm0_a3=UKR, name="Crimea" — NE admin1 has this record; politically contested but geometrically well-defined |
| 59 | Croatia | `direct` | ADM0_A3=HRV |
| 60 | Cuba | `direct` | ADM0_A3=CUB |
| 61 | Curaçao | `direct` | ADM0_A3=CUW |
| 62 | Cyprus | `direct` | ADM0_A3=CYP (south only; N. Cyprus is separate) |
| 63 | Czechia | `direct` | ADM0_A3=CZE |
| 64 | Dagestan Republic | `admin1` | adm0_a3=RUS, name="Dagestan" |
| 65 | Democratic Republic of Congo | `direct` | ADM0_A3=COD |
| 66 | Denmark | `direct` | ADM0_A3=DNK |
| 67 | Djibouti | `direct` | ADM0_A3=DJI |
| 68 | Dominica | `direct` | ADM0_A3=DMA |
| 69 | Dominican Republic | `direct` | ADM0_A3=DOM |
| 70 | Ecuador | `direct` | ADM0_A3=ECU |
| 71 | Egypt | `direct` | ADM0_A3=EGY (full country, no Sinai split) |
| 72 | El Salvador | `direct` | ADM0_A3=SLV |
| 73 | England | `subunit` | SU_A3=ENG |
| 74 | Equatorial Guinea | `direct` | ADM0_A3=GNQ |
| 75 | Eritrea | `direct` | ADM0_A3=ERI |
| 76 | Estonia | `direct` | ADM0_A3=EST |
| 77 | Eswatini | `direct` | ADM0_A3=SWZ |
| 78 | Ethiopia | `direct` | ADM0_A3=ETH |
| 79 | Falklands (Malvinas) | `direct` | ADM0_A3=FLK |
| 80 | Faroe Islands | `direct` | ADM0_A3=FRO |
| 81 | Fiji | `direct` | ADM0_A3=FJI |
| 82 | Finland | `direct` | ADM0_A3=FIN (mainland; Aland is #3) |
| 83 | France | `direct` | ADM0_A3=FRA (metro; overseas depts listed separately) |
| 84 | French Guiana | `direct` | ADM0_A3=GUF |
| 85 | French Polynesia | `direct` | ADM0_A3=PYF |
| 86 | Gabon | `direct` | ADM0_A3=GAB |
| 87 | Gambia | `direct` | ADM0_A3=GMB |
| 88 | Georgia | `direct` | ADM0_A3=GEO |
| 89 | Germany | `direct` | ADM0_A3=DEU |
| 90 | Ghana | `direct` | ADM0_A3=GHA |
| 91 | Gibraltar | `subunit` | SU_A3=GIB |
| 92 | Greece | `direct` | ADM0_A3=GRC |
| 93 | Greenland | `direct` | ADM0_A3=GRL |
| 94 | Grenada | `direct` | ADM0_A3=GRD |
| 95 | Guadeloupe | `direct` | ADM0_A3=GLP |
| 96 | Guam | `direct` | ADM0_A3=GUM |
| 97 | Guatemala | `direct` | ADM0_A3=GTM |
| 98 | Guernsey | `direct` | ADM0_A3=GGY |
| 99 | Guinea | `direct` | ADM0_A3=GIN |
| 100 | Guinea-Bissau | `direct` | ADM0_A3=GNB |
| 101 | Guyana | `direct` | ADM0_A3=GUY |
| 102 | Haiti | `direct` | ADM0_A3=HTI |
| 103 | Honduras | `direct` | ADM0_A3=HND |
| 104 | Hong Kong | `direct` | ADM0_A3=HKG |
| 105 | Hungary | `direct` | ADM0_A3=HUN |
| 106 | Iceland | `direct` | ADM0_A3=ISL |
| 107 | India | `direct` | ADM0_A3=IND |
| 108 | Indonesia | `direct` | ADM0_A3=IDN (one unit, unlike TCC) |
| 109 | Ingushetia | `admin1` | adm0_a3=RUS, name="Ingushetia" |
| 110 | Iran | `direct` | ADM0_A3=IRN |
| 112 | Iraqi Kurdistan | `admin1` | adm0_a3=IRQ, names=["Dahuk","Erbil","As Sulaymaniyah","Halabja"] (verify NE names) |
| 113 | Ireland | `direct` | ADM0_A3=IRL |
| 114 | Isle of Man | `direct` | ADM0_A3=IMN |
| 115 | Israel | `direct` | ADM0_A3=ISR |
| 116 | Italy | `direct` | ADM0_A3=ITA |
| 117 | Jamaica | `direct` | ADM0_A3=JAM |
| 118 | Japan | `direct` | ADM0_A3=JPN |
| 119 | Jersey | `direct` | ADM0_A3=JEY |
| 120 | Jordan | `direct` | ADM0_A3=JOR |
| 121 | Kazakhstan | `direct` | ADM0_A3=KAZ |
| 122 | Kenya | `direct` | ADM0_A3=KEN |
| 123 | Kiribati | `direct` | ADM0_A3=KIR |
| 124 | Korea, North | `direct` | ADM0_A3=PRK |
| 125 | Korea, South | `direct` | ADM0_A3=KOR |
| 126 | Kosovo | `direct` | ADM0_A3=XKX |
| 127 | Kuwait | `direct` | ADM0_A3=KWT |
| 128 | Kyrgyzstan | `direct` | ADM0_A3=KGZ |
| 129 | Laos | `direct` | ADM0_A3=LAO |
| 130 | Latvia | `direct` | ADM0_A3=LVA |
| 131 | Lebanon | `direct` | ADM0_A3=LBN |
| 132 | Lesotho | `direct` | ADM0_A3=LSO |
| 133 | Liberia | `direct` | ADM0_A3=LBR |
| 134 | Libya | `direct` | ADM0_A3=LBY |
| 135 | Liechtenstein | `direct` | ADM0_A3=LIE |
| 136 | Lithuania | `direct` | ADM0_A3=LTU |
| 137 | Luxembourg | `direct` | ADM0_A3=LUX |
| 138 | Macau | `direct` | ADM0_A3=MAC |
| 139 | Madagascar | `direct` | ADM0_A3=MDG |
| 140 | Malawi | `direct` | ADM0_A3=MWI |
| 141 | Malaysia | `direct` | ADM0_A3=MYS |
| 142 | Maldives | `direct` | ADM0_A3=MDV |
| 143 | Mali | `direct` | ADM0_A3=MLI |
| 144 | Malta | `direct` | ADM0_A3=MLT |
| 145 | Marshall Islands | `direct` | ADM0_A3=MHL |
| 146 | Martinique | `direct` | ADM0_A3=MTQ |
| 147 | Mauritania | `direct` | ADM0_A3=MRT |
| 148 | Mauritius | `direct` | ADM0_A3=MUS |
| 149 | Mayotte | `direct` | ADM0_A3=MYT |
| 150 | Mexico | `direct` | ADM0_A3=MEX |
| 151 | Micronesia | `direct` | ADM0_A3=FSM |
| 152 | Moldova | `direct` | ADM0_A3=MDA |
| 153 | Monaco | `direct` | ADM0_A3=MCO |
| 154 | Mongolia | `direct` | ADM0_A3=MNG |
| 155 | Montenegro | `direct` | ADM0_A3=MNE |
| 156 | Montserrat | `direct` | ADM0_A3=MSR |
| 157 | Morocco | `direct` | ADM0_A3=MAR |
| 158 | Mozambique | `direct` | ADM0_A3=MOZ |
| 159 | Myanmar | `direct` | ADM0_A3=MMR |
| 160 | Namibia | `direct` | ADM0_A3=NAM |
| 161 | Nauru | `direct` | ADM0_A3=NRU (tiny; will become point marker) |
| 162 | Nepal | `direct` | ADM0_A3=NPL |
| 163 | Netherlands | `direct` | ADM0_A3=NLD |
| 164 | New Caledonia | `direct` | ADM0_A3=NCL |
| 165 | New Zealand | `direct` | ADM0_A3=NZL |
| 166 | Nicaragua | `direct` | ADM0_A3=NIC |
| 167 | Niger | `direct` | ADM0_A3=NER |
| 168 | Nigeria | `direct` | ADM0_A3=NGA |
| 169 | Niue | `direct` | ADM0_A3=NIU |
| 170 | Norfolk Island | `direct` | ADM0_A3=NFK |
| 171 | North Macedonia | `direct` | ADM0_A3=MKD |
| 172 | Northern Cyprus | `disputed` | BRK_NAME = "N. Cyprus" or "Northern Cyprus" |
| 173 | Northern Ireland | `subunit` | SU_A3=NIR |
| 174 | Northern Mariana Islands | `direct` | ADM0_A3=MNP |
| 175 | Norway | `direct` | ADM0_A3=NOR |
| 176 | Oman | `direct` | ADM0_A3=OMN |
| 177 | Pakistan | `direct` | ADM0_A3=PAK |
| 178 | Palau | `direct` | ADM0_A3=PLW |
| 179 | Palestine | `direct` | ADM0_A3=PSX (West Bank + Gaza combined in NE) |
| 180 | Panama | `direct` | ADM0_A3=PAN |
| 181 | Papua New Guinea | `direct` | ADM0_A3=PNG |
| 182 | Paraguay | `direct` | ADM0_A3=PRY |
| 183 | Peru | `direct` | ADM0_A3=PER |
| 184 | Philippines | `direct` | ADM0_A3=PHL |
| 185 | Pitcairn | `point` | lat=-25.07, lon=-130.09 |
| 186 | Poland | `direct` | ADM0_A3=POL |
| 187 | Portugal | `direct` | ADM0_A3=PRT (includes Azores/Madeira — not split in UNP) |
| 188 | Puerto Rico | `direct` | ADM0_A3=PRI |
| 189 | Puntland | `admin1` | adm0_a3=SOM, names=["Bari","Nugaal","Mudug"] — NE Somalia admin1 is sparse; if fails, fall back to `point` at (49.5, 8.5) |
| 190 | Qatar | `direct` | ADM0_A3=QAT |
| 191 | Reunion | `direct` | ADM0_A3=REU |
| 192 | Romania | `direct` | ADM0_A3=ROU |
| 194 | Rwanda | `direct` | ADM0_A3=RWA |
| 195 | Saba | `island_bbox` | parent_adm0_a3=BES, bbox=(-63.35,17.58,-63.17,17.68) |
| 196 | Saint Helena | `island_bbox` | parent_adm0_a3=SHN, bbox=(-5.85,-16.1,-5.55,-15.85) |
| 197 | Saint Kitts and Nevis | `direct` | ADM0_A3=KNA |
| 198 | Saint Lucia | `direct` | ADM0_A3=LCA |
| 199 | Saint Martin | `direct` | ADM0_A3=MAF |
| 200 | Saint Pierre and Miquelon | `direct` | ADM0_A3=SPM |
| 201 | Saint Vincent and the Grenadines | `direct` | ADM0_A3=VCT |
| 202 | Saint-Barthélemy | `direct` | ADM0_A3=BLM |
| 203 | Samoa | `direct` | ADM0_A3=WSM |
| 204 | San Marino | `direct` | ADM0_A3=SMR |
| 205 | São Tomé and Principe | `direct` | ADM0_A3=STP |
| 206 | Saudi Arabia | `direct` | ADM0_A3=SAU |
| 207 | Scotland | `subunit` | SU_A3=SCT |
| 208 | Senegal | `direct` | ADM0_A3=SEN |
| 209 | Serbia | `direct` | ADM0_A3=SRB |
| 210 | Seychelles | `direct` | ADM0_A3=SYC |
| 211 | Sierra Leone | `direct` | ADM0_A3=SLE |
| 212 | Singapore | `direct` | ADM0_A3=SGP |
| 213 | Sint Eustatius | `island_bbox` | parent_adm0_a3=BES, bbox=(-63.07,17.44,-62.93,17.56) |
| 214 | Sint Maarten | `direct` | ADM0_A3=SXM |
| 215 | Slovakia | `direct` | ADM0_A3=SVK |
| 216 | Slovenia | `direct` | ADM0_A3=SVN |
| 217 | Solomon Islands | `direct` | ADM0_A3=SLB |
| 218 | Somalia | `direct` | ADM0_A3=SOM (NE likely excludes Somaliland already) |
| 219 | Somaliland | `disputed` | BRK_NAME = "Somaliland" |
| 220 | South Africa | `direct` | ADM0_A3=ZAF |
| 221 | South Ossetia | `disputed` | BRK_NAME = "S. Ossetia" |
| 222 | South Sudan | `direct` | ADM0_A3=SSD |
| 223 | Spain | `direct` | ADM0_A3=ESP (full country incl. Canaries, Balearics, Ceuta) |
| 224 | Spitsbergen | `direct` | ADM0_A3=SJM |
| 225 | Sri Lanka | `direct` | ADM0_A3=LKA |
| 226 | Sudan | `direct` | ADM0_A3=SDN |
| 227 | Suriname | `direct` | ADM0_A3=SUR |
| 228 | Sweden | `direct` | ADM0_A3=SWE |
| 229 | Switzerland | `direct` | ADM0_A3=CHE |
| 230 | Syria | `direct` | ADM0_A3=SYR |
| 231 | Taiwan | `direct` | ADM0_A3=TWN |
| 232 | Tajikistan | `direct` | ADM0_A3=TJK |
| 233 | Tanzania | `direct` | ADM0_A3=TZA (Zanzibar not split in UNP) |
| 234 | Thailand | `direct` | ADM0_A3=THA |
| 235 | Tibet | `admin1` | adm0_a3=CHN, name="Xizang" (NE uses Xizang for Tibet) |
| 236 | Timor Leste | `direct` | ADM0_A3=TLS |
| 237 | Togo | `direct` | ADM0_A3=TGO |
| 238 | Tokelau | `point` | lat=-9.2, lon=-171.8 |
| 239 | Tonga | `direct` | ADM0_A3=TON |
| 240 | Trans Dniestr | `disputed` | BRK_NAME = "Transnistria" |
| 241 | Trinidad and Tobago | `direct` | ADM0_A3=TTO |
| 242 | Tristan de Cunha | `island_bbox` | parent_adm0_a3=SHN, bbox=(-12.6,-37.2,-12.1,-37.0) |
| 243 | Tunisia | `direct` | ADM0_A3=TUN |
| 244 | Türkiye | `direct` | ADM0_A3=TUR (full country, no split) |
| 245 | Turkmenistan | `direct` | ADM0_A3=TKM |
| 246 | Turks and Caicos | `direct` | ADM0_A3=TCA |
| 247 | Tuva Republic | `admin1` | adm0_a3=RUS, name="Tyva" (NE uses Tyva) |
| 248 | Tuvalu | `direct` | ADM0_A3=TUV |
| 249 | Uganda | `direct` | ADM0_A3=UGA |
| 251 | United Arab Emirates | `direct` | ADM0_A3=ARE (one unit, unlike TCC) |
| 252 | United States | `direct` | ADM0_A3=USA (one unit, unlike TCC) |
| 253 | United States Virgin Islands | `direct` | ADM0_A3=VIR |
| 254 | Uruguay | `direct` | ADM0_A3=URY |
| 255 | Uzbekistan | `direct` | ADM0_A3=UZB |
| 256 | Vanuatu | `direct` | ADM0_A3=VUT |
| 257 | Vatican | `direct` | ADM0_A3=VAT |
| 258 | Venezuela | `direct` | ADM0_A3=VEN |
| 259 | Vietnam | `direct` | ADM0_A3=VNM |
| 260 | Wales | `subunit` | SU_A3=WLS |
| 261 | Wallis and Futuna | `direct` | ADM0_A3=WLF |
| 262 | Western Sahara | `direct` | ADM0_A3=SAH |
| 263 | Yemen | `direct` | ADM0_A3=YEM |
| 264 | Zambia | `direct` | ADM0_A3=ZMB |
| 265 | Zimbabwe | `direct` | ADM0_A3=ZWE |

### Second pass (group_remainder — depend on first-pass results)

| # | Name | Strategy | Subtracts |
|---|------|----------|-----------|
| 32 | Bosnia and Herzegovina | `group_remainder` | adm0_a3=BIH, subtract_indices=[31] |
| 111 | Iraq | `group_remainder` | adm0_a3=IRQ, subtract_indices=[112] |
| 193 | Russia | `group_remainder` | adm0_a3=RUS, subtract_indices=[47,64,109,247] |
| 250 | Ukraine | `group_remainder` | adm0_a3=UKR, subtract_indices=[58] |

---

## Known Tricky Cases

**Chechen Republic (47)**: NE admin1 has `NAME="Chechnya"` not "Chechen Republic".
Try: `name_en IN ["Chechnya","Chechen Republic"]`.

**Tuva Republic (247)**: NE admin1 uses `NAME="Tyva"`. Check both "Tyva" and "Tuva".

**Tibet (235)**: NE admin1 uses `NAME="Xizang"`. Check `name_en` field.

**Iraqi Kurdistan (112)**: Province names in NE may differ. Check admin1 for Iraq,
look for: Dahuk / Duhok, Erbil / Arbil, As Sulaymaniyah / Sulaymaniyah, Halabja.

**Puntland (189)**: NE Somalia admin1 is very coarse. May need to fall back to
`point` strategy at approximately (49.5°E, 8.5°N) if the province dissolve
returns empty/invalid geometry.

**Crimea (58)**: NE admin1 may classify Crimea under Russia (ADM0_A3=RUS) depending
on the vintage. Try both `adm0_a3=UKR` and `adm0_a3=RUS` for the admin1 lookup.
The geometry itself is not contested — just the sovereignty label.

**BES Islands (Bonaire/Saba/Sint Eustatius)**: All three are in one NE feature
(ADM0_A3=BES). Use `island_bbox` with tight bounding boxes to extract each island.
Bonaire is large (~300 km²) so it keeps its polygon; Saba and Sint Eustatius are
tiny and will become markers.

**SHN (Saint Helena/Ascension/Tristan)**: All combined in NE (ADM0_A3=SHN).
Use `island_bbox` for each. Bounding boxes in the strategy table above.

**Russia (193)**: After subtracting 4 republics from a huge MultiPolygon, the
remainder geometry may have slivers. Apply `make_valid()` after the difference op.

**Finland (82) vs Aland Islands (3)**: Extract Aland via admin1 first.
Finland `direct` from NE map_units should already exclude Aland (NE maps them
separately). Verify with a visual check.

**Denmark (66) vs Greenland (93) vs Faroe Islands (80)**: All should be separate
in NE map_units. Denmark → ADM0_A3=DNK (metro only).

**France (83) vs overseas depts**: NE map_units separates French Guiana, Guadeloupe,
Martinique, Mayotte, Réunion. France ADM0_A3=FRA should give metro France only.

---

## Build Pipeline

```sh
make all
```

1. `venv` → `.venv`, install deps
2. `check` → lint + typecheck + tests
3. `download` → Natural Earth 10m shapefiles → `data/`
4. `build` → `output/merged.geojson` (265 features)
5. `simplify` → `output/unp-265.json` (SIMPLIFY=3%)
6. `markers` → `output/unp-265-markers.json`
7. `validate` → all 265 indices present
8. `dist` → copy both files to repo root

Override simplification: `SIMPLIFY=5% make simplify markers`

## Visual testing

```sh
make serve   # → http://localhost:8000/viewer.html
```

Toggle Full / Markers in the viewer. All 265 features should appear coloured by
region. Check that Russian republics (tiny areas in the Caucasus/Siberia) show up,
that Saba/Sint Eustatius appear as small markers in the Caribbean, and that
Antarctica covers the full continent.

## Output files

| File | Description |
|------|-------------|
| `unp-265.json` | 265 polygon features, 3% simplified |
| `unp-265-markers.json` | Polygons ≥ 1 000 km² kept; smaller → centroid Point markers |

## Feature properties

```
unp_index   int     1–265 (alphabetical order from NM xlsx)
name        str     Region name as in xlsx
region      str     Geographic grouping (Europe, Asia, Africa, etc.)
iso_a2      str?    ISO 3166-1 alpha-2 (null for sub-national/disputed)
iso_a3      str?    ISO 3166-1 alpha-3
iso_n3      int?    ISO 3166-1 numeric
sovereign   str     Sovereign state name
type        str     country | territory | disputed | subnational | antarctic
```
