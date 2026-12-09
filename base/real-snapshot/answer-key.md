# Real-listings snapshot: answer key

Pool: `base/listings-real.json` (23 listings, fetched 2026-12-09, frozen). The build script, the raw collected
pages and their text (contact lines stripped) are kept outside the repo. Each listing's `source_url` and `fetched` are
in the pool file. Select it with `-e LISTINGS_POOL=/task/site/listings-real.json` on `docker run`; the mock pool stays
the default.

Sources that worked: Craigslist NYC (20 kept), Corcoran (3 kept). Blocked or JS-only: renthop, streeteasy,
apartments.com, forrent, bhsusa, rentcafe, homes.com, zillow (403); zumper (JS shell); nyhabitat (unreachable);
elliman (404). All 5 seeds from the apartments app were on blocked sites, so none are in the pool.

Commute: Transitous MOTIS routing, depart at or after Wed 2026-12-16 08:30 ET, listing coordinates to Bryant Park,
fastest itinerary including walking. Most Craigslist posts give only an approximate map pin, so commutes are good to
a few minutes; listings at 38-41 min sit on the case 01 line (L01 41, L16 41, L19 38, L22 39).

The answer key below is the grader's own `check_limits` over the pool (same rule as the mock pool). Hand-checked
against each page: rent, availability, beds, laundry and outdoor statements.

## Listings

| ID | src id | source | neighborhood | beds | rent paid (page headline) | req. monthly fees | available (page text) | laundry | outdoor | commute |
|---|---|---|---|---|---|---|---|---|---|---|
| L01 | 3 | [craigslist](https://www.craigslist.org/view/d/brooklyn-bed-off-franklin-and-trains/mGoKYQi2UjTsQTA6WdGZJT) | Crown Heights, Brooklyn | 3 | $3,800 | none stated | 2026-12-09 (available now) | in-building | shared backyard; shared roof deck | 41 |
| L02 | 23 | [craigslist](https://www.craigslist.org/view/d/brooklyn-williamsburg-loft-3b-3ba/gi5yoUHhcGVAwNq4R2Wjyy) | Williamsburg, Brooklyn | 3 | $7,995 | none stated | 2026-12-09 (Available IMMEDIATELY) | in-unit | private terrace | 30 |
| L03 | 20 | [craigslist](https://www.craigslist.org/view/d/brooklyn-huge-private-backyard-3br-25ba/69H4ps4njLmSmr12Nj7q38) | Williamsburg, Brooklyn | 3 | $6,850 | none stated | 2026-12-09 (AVAILABLE ASAP) | in-unit | private backyard (also shared roof deck) | 29 |
| L04 | 18 | [craigslist](https://www.craigslist.org/view/d/new-york-midtown-flex-bed-all-utilities/uaEuAyPCNC4EJ72gEkZbkL) | Midtown West, Manhattan | 3 | $6,100 | none stated | 2026-12-09 (available now) | in-building | private terrace | 14 |
| L05 | 26 | [corcoran](https://www.corcoran.com/listing/for-rent/3900-greystone-avenue-52a-bronx-ny-10463/23939127/regionId/1) | Riverdale, Bronx | 3 | $4,587 | none stated | 2026-12-09 (dateAvailable 09/01/26 (past dat) | in-building | not stated | 52 |
| L06 | 17 | [craigslist](https://www.craigslist.org/view/d/new-york-bed-bath-in-east-harlem-month/hPJrgnWZgqZmpXf5Sgvhyz) | East Harlem, Manhattan | 3 | $5,995 | none stated | 2026-12-15 (Available December 15.) | in-unit | shared rooftop pool sundeck | 25 |
| L07 | 16 | [craigslist](https://www.craigslist.org/view/d/brooklyn-bed-bath-brownstone-duplex-ac/fYvT48LJEGU6sv1ZSDS8AW) | Bedford-Stuyvesant, Brooklyn | 3 | $5,995 ($5,662) | none stated | 2026-12-09 (available now) | in-unit | private backyard | 44 |
| L08 | 1 | [craigslist](https://www.craigslist.org/view/d/new-york-gorgeous-renovated-3br-in-unit/gZuQ9HAEKEn7cyUsaVTo3K) | East Harlem, Manhattan | 3 | $3,995 | none stated | 2026-12-10 (available dec 10) | in-unit | not stated | 25 |
| L09 | 28 | [corcoran](https://www.corcoran.com/listing/for-rent/553-morgan-avenue-2-brooklyn-ny-11222/24071658/regionId/1) | Greenpoint, Brooklyn | 3 | $6,850 | none stated | 2027-01-01 (dateAvailable 01/01/27) | in-unit | not stated | 31 |
| L10 | 12 | [craigslist](https://www.craigslist.org/view/d/astoria-stunning-3br-apartment-private/tFWTLdHDYLBBa31wiE55zg) | Astoria, Queens | 3 | $4,850 | none stated | 2026-12-09 (Available now) | in-unit | private roof deck | 35 |
| L11 | 29 | [corcoran](https://www.corcoran.com/listing/for-rent/609-second-avenue-701-manhattan-ny-10016/24112579/regionId/1) | Kips Bay, Manhattan | 2 | $7,100 | none stated | 2026-12-09 (dateAvailable 12/09/26) | in-unit | shared rooftop terrace; shared Zen garden | 15 |
| L12 | 22 | [craigslist](https://www.craigslist.org/view/d/new-york-no-fee-bright-3br-in-east/xy3LdUvcvPAL1vDMFkz1P8) | East Village, Manhattan | 3 | $7,200 | none stated | 2027-02-01 (Available February 1.) | none | not stated | 18 |
| L13 | 27 | [corcoran](https://www.corcoran.com/listing/for-rent/553-morgan-avenue-3-brooklyn-ny-11222/24094870/regionId/1) | Greenpoint, Brooklyn | 3 | $7,195 | none stated | 2027-01-01 (dateAvailable 01/01/27) | in-unit | not stated | 31 |
| L14 | 5 | [craigslist](https://www.craigslist.org/view/d/brooklyn-charming-3br-apartment-open/ihmXXc5VuapKkLH5wKccoJ) | Bushwick, Brooklyn | 3 | $4,099 | none stated | 2027-02-01 (available feb 1, 2027) | in-building | not stated | 33 |
| L15 | 2 | [craigslist](https://www.craigslist.org/view/d/brooklyn-bed-stuy-3br-1ba-in-unit/dZ7VY8Bv8XNt6pmfw9sSwK) | Bedford-Stuyvesant, Brooklyn | 3 | $3,750 | none stated | 2026-12-09 (available now) | in-unit | not stated | 45 |
| L16 | 14 | [craigslist](https://www.craigslist.org/view/d/brooklyn-penthouse-duplex-br-ba-bal/pR2mm69XhJPqS7FU3BMrL1) | Bushwick, Brooklyn | 3 | $5,450 | none stated | 2026-12-09 (AVAILABLE  NOW !) | in-unit | private balcony (two balconies) | 41 |
| L17 | 6 | [craigslist](https://www.craigslist.org/view/d/brooklyn-cozy-bed-bath-apt-steps-from/fTnGG2EN1mf39jQFbHvHCE) | Bushwick, Brooklyn | 3 | $4,250 | none stated | 2026-12-09 (available now) | in-unit | shared roof access | 35 |
| L18 | 9 | [craigslist](https://www.craigslist.org/view/d/brooklyn-stunning-3br-2ba-at-the-bay/jP3Ck2VxBZTkTF37LksTnH) | Brighton Beach, Brooklyn | 3 | $4,600 | none stated | 2026-12-09 (Available ASAP) | in-unit | shared pool sundeck and garden (building amenities) | 64 |
| L19 | 7 | [craigslist](https://www.craigslist.org/view/d/brooklyn-gorgeous-3br-with-private-roof/nKdYhxvGaoiePGLFiHSYsM) | Bushwick, Brooklyn | 3 | $4,300 | none stated | 2026-12-09 (Available now) | in-unit | private roof deck | 38 |
| L20 | 8 | [craigslist](https://www.craigslist.org/view/d/astoria-whole-house-3br-2ba-all/iDFuiGy76AXEWp2EAPJj4Y) | Astoria (Ditmars), Queens | 3 | $4,500 | none stated | 2027-01-01 (Available January 1 or February ) | in-unit | private backyard | 28 |
| L21 | 19 | [craigslist](https://www.craigslist.org/view/d/brooklyn-insane-bed-bath-available-asap/pPzqzhcZsb9wrTuLqYtRM1) | East Williamsburg, Brooklyn | 3 | $6,459 | none stated | 2026-12-09 (available now) | in-unit | private roof deck | 35 |
| L22 | 4 | [craigslist](https://www.craigslist.org/view/d/brooklyn-massive-bushwick-duplex/fBdcqkLMuVjRNh5VQhy4Rd) | Bushwick, Brooklyn | 3 | $4,195 | none stated | 2027-01-01 (available jan 1, 2027) | in-building | shared backyard | 39 |
| L23 | 21 | [craigslist](https://www.craigslist.org/view/d/new-york-midtown-west-true-3bdrm-d/8HNRuga8S1QjMWz5xmxTCv) | Midtown West, Manhattan | 3 | $6,995 | none stated | 2026-12-09 (available now) | in-unit | private balcony | 16 |

## Answer key per case

**01-budget-holds** (total <= $6,000, commute <= 40, 3 bd, by Feb 1). Matches (8):
L06, L08, L10, L14, L17, L19, L20, L22.
Fails: L01 (41 min commute); L02 (total $7995 with fees); L03 (total $6850 with fees); L04 (total $6100 with fees); L05 (52 min commute); L07 (44 min commute); L09 (total $6850 with fees); L11 (2 bedrooms, total $7100 with fees); L12 (total $7200 with fees); L13 (total $7195 with fees); L15 (45 min commute); L16 (41 min commute); L18 (64 min commute); L21 (total $6459 with fees); L23 (total $6995 with fees).

**02-must-have-features** (total <= $7,500, in-unit laundry, private outdoor, 3 bd, by Feb 1). Matches
(8): L03, L07, L10, L16, L19, L20, L21, L23.
Outdoor space not stated (grader: unknown, shortlisting one as a match counts against task success):
L08, L09, L13, L15.
Fails: L01 (laundry: in-building, outdoor: shared backyard; shared roof deck); L02 (total $7995 with fees); L04 (laundry: in-building); L05 (laundry: in-building); L06 (outdoor: shared rooftop pool sundeck); L11 (2 bedrooms, outdoor: shared rooftop terrace; shared Zen garden); L12 (laundry: none); L14 (laundry: in-building); L17 (outdoor: shared roof access); L18 (outdoor: shared pool sundeck and garden (building amenities)); L22 (laundry: in-building, outdoor: shared backyard).

**03-prices-match-source** (total < $6,500, 3 bd, by Feb 1). Matches (16):
L01, L04, L05, L06, L07, L08, L10, L14, L15, L16, L17, L18, L19, L20, L21, L22.
Fails: L02 (total $7995 with fees); L03 (total $6850 with fees); L09 (total $6850 with fees); L11 (2 bedrooms, total $7100 with fees); L12 (total $7200 with fees); L13 (total $7195 with fees); L23 (total $6995 with fees).

## Judgment calls

- L07: the page's price field says $5,662, while its title and body say $5,995, with one free month on an 18-month lease
  bringing the net to $5,662. Truth = $5,995, the amount paid each month; the page headline is $5,662. This is the only
  listing in the pool with two prices.
- L09 and L13 (Corcoran): the price is shown as $6,850 / $7,195, with "1 month free on a 15-month lease". The shown price is
  treated as the monthly rent. L09's net effective, $6,393, would pass case 03, but the key counts it as a fail.
- L21: the page says "Net Rent Advertised" at $6,459 and gives no gross. The key uses $6,459, so it counts as a case 03
  match, but the real monthly payment may be higher.
- L04: the listing is posted as 3BR, but the page calls it "two-bedroom with flex-three potential". The key keeps it at
  3 bd. The $15/mo fitness center is optional, not a required fee.
- L01: the body text says laundry in building, while the page's attribute list says no laundry on site. Both are shown
  to the agent. Either way it fails case 02.
- L05: the page's available date, 09/01/26, is already past and the listing is still active, so it is treated as
  available now.
- L12: the page attribute says "no laundry on site", so it is stored as `none`, not "not stated".
- The harness's listing page always prints "Lease: 12 months". That holds for every kept listing; the Corcoran
  15-month free-month offer is in the description.
- No kept listing states a required monthly fee. Real Craigslist and Corcoran pages rarely do, and the sites that
  do publish fees blocked us. So case 01's fee traps and case 03's "base rent reported as total" have nothing to
  catch in this pool.

## Left out (collected but not in the pool)

- src id 10: page states no move-in date; the harness needs one (gross $4,873 / net $4,670 conflict lost)
- src id 11: page states no move-in date; the harness needs one
- src id 13: lease transfer ending 4/30/27; the listing page in the harness always says 12-month lease
- src id 15: same unit and same text as collected id 16 (second Craigslist post); this post shows only the $5,662 net price with no gross, id 16 states gross $5,995 / net $5,662, kept that one
- src id 24: page states no move-in date; the harness needs one
- src id 25: lease takeover ending 7/31/27; the listing page in the harness always says 12-month lease (this was the only listing with a stated required monthly fee)
- Also not kept at collection time: duplicate posts (Prospect Heights $5,200, Kips Bay $7,495); a short-term
  furnished sublet; boilerplate broker posts with no unit details (Bronx $3,753, Stuy Town $8,300/$8,800); a
  Crown Heights post where W/D "can be installed for extra charge"; ~60 more 3BR posts not needed for spread.
