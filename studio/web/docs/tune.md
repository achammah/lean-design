# Tune the weights to your taste

Every rule takes points off a score by a weight. In Tune a person says which of two designs is better. From those picks the studio fits that person's weights, and their readings are scored the way they judge.

Each person has their own picks and weights. On a shared studio a person is the cookie `lean_person`, as for [your key](#/docs/key).

## A pick

A pick compares two designs of one set, a group of screens of one kind. You do one of three things:

- Pick the better design: `a`, `b` and `winner`.
- Skip the pair: send `winner` as `null`. A skip is saved and does not count.
- Undo the last pick. You can undo again, back to the first pick.

## A pair can come back

Every fifth pair is one you decided at least 20 pairs ago, with the two sides swapped. It shows how steady your taste is. In the state, `self.repeats` counts the pairs that came back and `self.same` counts those you picked the same way.

Of the other pairs, every second one holds a design you have not met. The rest pair two designs of a near rating.

## Which picks count

A pick counts when it names a winner, it was not undone, and the studio holds a reading of both designs. `counted` is that number. The fit starts at 30 counted picks (`start`), then runs again at every tenth pick. A failed fit keeps the last weights. So does a fit that is not usable. Weights that are in use stay in use, and `fitted_on` says on how many picks they were fitted. The Tune page counts on to 200 picks (`settled`). The fit keeps running after that.

## Where the designs and the starting weights come from

Your weights start from the house weights, fitted the same way on the operator's picks. With none, each rule starts at its library weight. The online studio starts with its own 24 designs, four sets of six, all drawn by the studio itself.
Signed in, you can add your own designs. On the Tune page, "Your designs" takes up to 24 pictures, and each one costs one reading. With two or more, a set "Your designs" appears. Only you see it, and the studio's weights never use it.

## When your weights are applied

Your weights are applied only when they predict your picks better than the starting weights. The fit checks this on picks it did not see. The share your weights get right is `agreement.mine`. The same share for the starting weights is `agreement.house`. The state says `usable: true` or `usable: false`. They are also left out when they would move the median score by more than 10 or scramble the order of the scores. The Tune page then says "Not applied yet" with the reason, and hides the moved weights, the example and the switch. Your scores stay as they were. The page reads the figure as "Predicts my picks" and the share out of 100. Then it says "the tool alone" with the starting weights' share, and "from 40 picks". That count is `agreement.picks`, the picks of the fit the figure comes from. While a newer fit runs for a higher count, `refit_for` holds that count and the page says "Updating to 50". A weight at the lowest or highest multiple the fit can give reads "the least" or "the most". The multiples are in `bounds.weight`, as the fit states them. Under the figure the page adds "of picks it had not seen". The list of tunings writes "75 of 100". Before the first usable fit, the opening line ends "Next try at 40 picks." The count comes from `next_fit`. A pill "Weights" beside the reset opens the list of weights; the key W stays. That list shows each weight and its multiple of the tool's, as "12.0 · ×4.0". It names the repeat check "Same pick twice". Until a tuning is on, the reset reads "Set my picks aside". 

```json
{"usable": false, "why": "your weights do not pick better than the house weights on picks they did not see", "use": false}
```

While they are not usable, `PUT /api/tune/use` with `"on": true` answers 409 with the reason. Once they are usable they are on by themselves, and you can turn them off.

## The order changes, the scale stays

Your weights change which design scores higher. The median score and the share of top scores stay the same as under the starting weights.

## Every weight

- A fault weight, one for each rule: how many points a broken rule takes off. It stays between a quarter and four times its start.
- A strength weight: a rule that is kept with a confidence of 0.90 or more adds a little to the score. It stays between 0 and 3.

`GET /api/tune/weights` lists them all, the largest move first. Each row holds the `default` of the library, the `house` weight and `mine`. `mine` is `null` before your weights are usable.

## Sets, pairs, picks and undo

The `picks` of a set are your decided picks in it. Ask for a pair with `set` as an id, or `any`. The `repeat` is true when the pair came back. Open `pic` for the picture. The `ms` is how long you looked. Two designs of two sets answer 400.

The answer of a pick shows the score of each design under the house weights, and which one the tool prefers.

```bash tune
curl -s http://127.0.0.1:8620/api/tune/sets
curl -s "http://127.0.0.1:8620/api/tune/next?set=landing"
curl -s -X POST http://127.0.0.1:8620/api/tune/pick -H "Content-Type: application/json" -d '{"a": "landing-20", "b": "landing-07", "winner": "landing-07", "ms": 900}'
curl -s -X POST http://127.0.0.1:8620/api/tune/undo
```

```ndjson answer
[{"id": "landing", "name": "Landing pages", "count": 20, "closed": false, "picks": 50}, {"id": "forms", "...": "..."}]
{"pair": [{"id": "landing-20", "w": 100, "h": 100, "pic": "/api/tune/pic/landing-20"}, {"id": "landing-07", "...": "..."}], "set": {"id": "landing", "name": "Landing pages"}, "repeat": false}
{"state": {"picks": 101, "counted": 101, "...": "..."}, "reveal": {"a": 41, "b": 60, "tool_prefers": "landing-07"}}
{"state": {"picks": 100, "counted": 100, "...": "..."}}
```

## State, weights and ranking

The list `moved` holds the 8 weights that moved most. The `example` is the design whose score changed most. The `fit.status` is one of `waiting`, `running`, `ready`, `unusable` or `failed`. Before the first fit, `usable` is `null`.

The rating of a design starts at 1500 and moves by at most 32 with each pick. The figure `steady` says how well two random halves of your picks agree on the order. It is `null` under 40 picks.

```bash tune
curl -s http://127.0.0.1:8620/api/tune/state
curl -s http://127.0.0.1:8620/api/tune/weights
curl -s "http://127.0.0.1:8620/api/tune/ranking?set=landing"
```

```ndjson answer
{"picks": 100, "counted": 100, "skips": 0, "start": 30, "settled": 200, "agreement": {"mine": 0.83, "house": 0.71, "n": 100}, "self": {"repeats": 9, "same": 7}, "moved": [{"rule": "A11Y-2", "name": "Text alternatives", "kind": "fault", "mine": 8.869, "house": 3.0, "default": 3.0}, "..."], "example": {"id": "landing-06", "house": 61, "mine": 34, "...": "..."}, "use": true, "fit": {"status": "ready", "text": "Fitted on 100 picks."}, "usable": true, "why": null}
[{"rule": "A11Y-2", "name": "Text alternatives", "kind": "fault", "default": 3.0, "house": 3.0, "mine": 8.869}, "..."]
{"designs": [{"id": "landing-11", "rating": 1586, "games": 6, "wins": 6}, "..."], "steady": 0.446}
```

## Whose weights gave a score

A reading holds the `score` as you see it. The field `score_by` says whose weights gave it, `mine` or `tool`. The field `score_tool` is the score under the weights of the library. The field `score_house` is the score under the house weights. Nothing is read again, and only the score is worked out under your weights.

```bash tune
curl -s -F file=@screen.png http://127.0.0.1:8620/api/assess
```

```json answer
{"score": 65.9, "...": "..."}
```

```bash tune
curl -s http://127.0.0.1:8620/api/assessments/<id>
```

```json answer
{"score": 23, "score_house": 65.9, "score_tool": 65.9, "score_by": "mine"}
```

## Turn off and reset

On the Tune page the switch "Mine on my readings" does the same as `PUT /api/tune/use`. With `"on": false` the same reading shows `score` 65.9 and `score_by` `tool`. Send `"on": true` to turn it on again.

Reset puts you back on the starting weights. Your picks file is renamed with a time stamp and not deleted. On the Tune page, press "Reset my tuning" at the foot of the panel. A window asks once before it resets.
Signed in, your picks, tunings and corrections are kept in your account. They follow you to another browser and survive a new version of the studio. Picks made before you sign in move to your account only when it has no work yet; nothing is merged.

```bash tune
curl -s -X PUT http://127.0.0.1:8620/api/tune/use -H "Content-Type: application/json" -d '{"on": false}'
curl -s -X POST http://127.0.0.1:8620/api/tune/reset
```

```ndjson answer
{"state": {"use": false, "usable": true, "...": "..."}, "use": false}
{"state": {"picks": 0, "counted": 0, "usable": null, "...": "..."}, "kept_as": "picks-..."}
```

## Earlier tunings

A reset keeps your picks, and so does a switch to another tuning. On the Tune page the part "Tunings" appears at the foot of the panel, above "Reset my tuning", as soon as one earlier tuning exists. It lists them newest first, five lines at a time; the rest scroll inside the part. A line holds the tuning's name, or its date when it has none, and the button "Use". A tuning whose weights were never usable has the words "not used" in place of the button. Its time is the server's clock with its zone, `at`, which the browser shows in the visitor's own zone. Under the name stand the count of picks and, when the tuning has one, its agreement figure in %. Press a name to type a new one of at most 40 characters: Enter saves it, Escape gives it up. "Use" opens a window with the tuning, its picks, your current picks and what happens to them. After "Use" the panel shows that tuning's counts, the list holds the tuning you just set aside, and the notice "Tuning in use" appears. The list comes from `GET /api/tune/tunings`, a switch from `POST /api/tune/tunings/{id}/use`, a name from `PUT /api/tune/tunings/{id}`.

Next: [Read the rules](#/docs/rules) for the rules the weights belong to.
