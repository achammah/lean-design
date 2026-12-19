# Score a site

Type the address of a public site on the first page and press "Score it". The studio opens the site in its own browser and takes the picture of the whole page at a width of 1440. It reads that picture like any picture. The reading page is the usual one, with the score.

## What happens

1. The wait shows four steps (Finding the site, Loading the page, Scrolling to its end, Taking the picture), then the usual steps of a reading. The page is scrolled once to its end so that late parts load.
   A heavy page takes longer: every part of the picture gets the time it needs, up to about three and a half minutes in all.
   When the browser cannot hold the page, the studio tries once more another way and shows the step "Trying another way".
2. The reading page shows the picture of the whole page and the score of 100. A page longer than 8 screens (7,200 px) is cut there, and the reading holds `page_cut`: "The page is cut after 8 screens."
3. The reading keeps the address it came from, in the field `address` of the reading.

## Over HTTP

```text
POST /api/assess/site            {"address": "yoursite.com"}
POST /api/assess/site?stream=1   the same, one JSON object per line
```

With `stream=1` the first lines are `{"step": {"n": 1, "of": 5, "text": "Finding the site"}}` and one more for each step, then `{"picture": {"size": [1440, 900], "jpeg": "<base64>"}}`, then the events of a reading, then `{"done": <the reading>}`. An address that cannot be scored answers one plain sentence in `{"error": "..."}` and starts no reading.

## What is refused

| Address | Answer |
|---|---|
| Not http or https, a user or password in it, a port other than 80 or 443 | This is not a public web address. |
| This machine, a private network, a link-local or cloud metadata address, `localhost`, a name ending in `.local` or `.internal` | This is not a public web address. |
| A name that resolves to one such address among others | This is not a public web address. |
| A redirect to one of the above, or more than 3 redirects | This is not a public web address. / The site sends you around too many times. |
| No answer in 20 seconds | The site did not answer in 20 seconds. |

When no scheme is typed, https is added. A request that the page makes to a refused address is blocked; the page still loads. The browser has no stored sign-in and keeps no download. Only the picture is kept, no content of the page.

A page that cannot be held answers "The page is too heavy for the site's browser."

A page whose lower part did not show answers "The page did not finish loading. Try again in a moment."

Neither answer starts a reading.

A site that asks for a sign-in or answers with an error cannot be scored. The studio resolves the name of a site once and checks every address it gives. It connects to that checked address, so a later different answer changes nothing.

## Share the score on X

A reading made from a site address has a button "Share" beside "Correct". A press makes a public page for that reading, once. A window then shows the score card, a ready post and three buttons.

- "Post on X" opens X in a new tab with the post and the link.
- "Copy link" copies the link of the page.
- "Save picture" downloads the card, to attach by hand.

The post reads "example.com scores 66 of 100 on Lean Design. Score your site:". The person may change it, up to 240 characters.

The route `/api/assessments/{aid}/share` takes GET (`{"can": true}` or `{"can": false}`) and POST. POST answers `{"slug", "link", "post", "card"}`, and a second call answers the same share. Only the person the reading belongs to may share it. A shared link keeps working; it shows only the site, its score and the day.

A reading made from a dropped picture answers 400: "Only the score of a site read from its address can be shared."

The link `/s/<token>` holds its own data, signed, so it needs no file and outlives a deploy. It needs no sign-in and sets no cookie. It holds the preview tags that X reads. The card `/s/<token>/card.png` is 1200 by 630. After a deploy it is drawn again from a new first screen of the site. When the site does not answer, it has no picture. Both show the host, the score, the day and the top of the site's picture, and nothing else of the reading.

The links are signed with `STUDIO_SHARE_SECRET`. When it is not set, the studio derives the key from `STUDIO_OPERATOR_TOKEN`, or keeps a random one in its data folder. Changing the key ends every link made before.
