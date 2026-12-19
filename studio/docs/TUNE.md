# Tune: contract

## The loop
A person opens Tune, sees two designs of one set, picks one. The pick is saved for that person. From 30 picks on the site fits that person's weights, starting from the house weights. The person's readings show the score under those weights.

## Data (studio/data/tune/, never in git)
- pool.json: {"designs": [{"id", "picture" (file under pics/), "set", "source", "product", "shape", "size"}], "sets": [{"id", "name", "count"}]}
- pics/<id>.jpg
- readings.json: {"<design id>": {"score", "verdicts": {"<rule id>": {"v", "p"}}, "marks"}} (one reading per design, made once)
- house/picks.jsonl and house/weights.json: the imported picks and the weights fitted on them
- people/<person>/picks.jsonl (append only; a pick {"a", "b", "winner" or null, "ms", "at", "set"}; an undo {"undo": true, "at"}), people/<person>/weights.json, people/<person>/use.json
- <person> is the site's own identity (server/keys.py person_id; "local" on a private machine).

## Engine: engine/taste.py
- features(reading) -> (faults, strengths): faults[rule] = p * cost of the verdict, exactly as engine/score.py (broken 1, partly and unsure from calibration.json, else 0); strengths[rule] = p when the verdict is kept and p is 0.90 or more, else 0.
- loss(reading, weights, gains) = sum(weights[rule] * faults[rule]) - sum(gains[rule] * strengths[rule]), never under 0. With the default weights and no gains it equals the loss of engine/score.py (a test proves it on real readings).
- score(reading, profile=None): the score of engine/score.py computed from that loss; profile None gives today's score exactly. points and gain follow the same weights, so score plus the points of all changes stays 100 (a test proves it under a profile).
- fit(picks, readings, prior, groups=5, seed=17) -> {"weights", "gains", "curve", "picks", "agreement": {"mine", "prior", "n"}, "usable", "why", "fitted", "penalty", "boost"}: a pick (a, b, winner) is right when the winner has the lower loss; logistic fit on loss differences (the loss of a design is its weighted faults, less the gains of its strengths, which take away at most half of that sum). Every weight stays between a quarter and four times its default, every gain between 0 and 3. A penalty pulls each weight to its start, or to its start times the mean change of its family (rules named alike: COLOR, TYPE, ...), and each gain to 0. Chosen on designs held out inside the training part, by the share of held-out picks picked right (the log loss breaks a tie): the penalty (0.001 to 10), the logistic temperature (1, 4 or 16 steps per mean loss difference), then whether a rule is pulled to its family (no, or 1 or 10 times the penalty) and how hard a gain is pulled to 0 (1, 100 or 1000 times a weight's pull). Weights differ rule by rule; the family pull is what the held-out picks set. agreement.mine is measured on picks that touch a design held out of the fit (5 groups of designs); agreement.prior is the starting weights' figure on the same picks.
- The profile carries its own curve {scale, power} (curve_for): on the reference readings its median score and its share of scores at 99 or more equal those under the default weights, so the weights set the order and the curve keeps the scale. The power stays within 1 to 8. A profile without a curve uses today's curve.
- usable (true or false, and why: one sentence for the person for each failed check, in shares of 100, ending with what to do): the median score moves by at most 10, the share of scores at 99 or more grows by at most 5 points (the curve holds the scale), agreement.mine on picks left out of the fit is at least 0.5 plus one standard error (0.5 / sqrt(n)): weights that predict a person no better than a coin are refused at every count; and agreement.mine is not below the starting weights' figure by more than that standard error. The order of the scores may differ from the default order: that is what a taste is. A profile that is not usable is still returned.
- Under 30 standing picks fit returns the prior unchanged and says so.
- Pure functions, plain numpy, no network, no file writes. Tests in tests/engine/test_taste.py, each able to fail.

## Server: server/taste.py and its routes
Person = keys.person_id as for /api/key. All under /api/tune:
- GET sets -> [{"id", "name", "count", "picks"}]
- GET next?set=<id or any> -> {"pair": [{"id", "w", "h", "pic"}, ...], "set": {"id", "name"}, "repeat": bool}. Only two designs of one set. Every fifth pair repeats an earlier decided pair of this person with the sides swapped. Of the other pairs, every second is any design of the set not yet met, the others the nearest in rating.
- POST pick {"a", "b", "winner" or null, "ms"} -> {"state", "reveal": {"a": score, "b": score, "tool_prefers": id or null}} (scores under the house weights)
- POST undo -> {"state"}
- GET state -> {"picks", "skips", "start": 30, "settled": 200, "agreement": {"mine", "house", "n"}, "self": {"repeats", "same"}, "moved": [{"rule", "name", "kind" (fault or strength), "mine", "house", "default" (0 for a strength)}] (the 8 that moved most), "example": {"id", "house", "mine"} or null, "use": bool, "usable": bool or null (null before any fit), "why": one sentence for the person or null, "house": {"picks", "agreement": {"mine", "prior", "n"}, "usable"}, "counted" (the picks the fit counts: decided, standing, both designs with a reading; the start at 30 and the fit's start follow it), "fitted_on" (the counted picks of the set in use, or null), "screens": up to 3 of the person's newest readings as {"id", "name", "pic", "score_tool", "score_mine" or null}}. Each item of "moved" and each row of GET weights also carries "say", the rule's plain sentence or null. The example carries "pic", "set", "w", "h". A refit that is not usable never replaces a usable stored set. A reading carries "score_tool" and "score_by" ("mine" or "tool")
- PUT use {"on": bool}: the person's readings show the score under their weights (on by itself from the first usable fit; the person can turn it off). {"on": true} answers 409 with the reason while the person's weights are not usable.
- GET weights -> [{"rule", "name", "kind" (fault or strength), "default", "house", "mine" (null before a usable fit of the person)}]: every default rule once as a fault, and a strength line for each rule with a gain in the house or the person's weights; sorted by the size of the move (mine against house, else house against default), largest first.
- A fitted set of weights is stored whole, as the fit returns it (weights, gains, curve, agreement, usable, why and the settings the fit chose), and passed whole to the engine for every score. It is applied only when "usable" is true; a stored set without "usable" counts as not usable.
- GET ranking?set=<id> -> {"designs": [{"id", "rating", "games", "wins"}], "steady": number or null} (Elo start 1500, step 32, in file order; steady = mean rank agreement of two random halves of the picks, null under 40 picks)
- POST reset: the person's picks file is renamed with a time stamp, never deleted; the weights go back to the house weights. On the page: "Reset my tuning" at the foot of the panel, shown from the first pick; a window asks once (picks set aside, weights after, screens after)
- GET tunings: the person's tunings, the current one first, then every one set aside, newest first: [{"id" (a time stamp, or "current"), "at" (when it was set aside), "picks", "usable", "agreement" or null, "name"}]
- POST tunings/<id>/use: the current picks, weights and use switch are set aside under a new time stamp as reset does, then the chosen tuning becomes the current one -> {"state", "kept_as"}; nothing is deleted or overwritten; an unknown id is a 404 with a sentence
- PUT tunings/<id> {"name"}: a name of at most 40 characters stored beside the tuning, returned by the list
- GET pic/<id> -> the picture
- The fit runs after every tenth pick from 30 on, off the request path; a failed fit keeps the last weights and is logged.
- A reading (GET /api/assessments/<id> and the list) gains "score_house" and, when the person uses their weights, "score" under them; nothing is called again.
- A command (python -m server.taste_seed <pool.json> <pics dir> <readings table> [<picks.jsonl>]) loads a pool, its readings and optional house picks into data/tune.
- Tests in tests/server/test_taste_server.py (its own name: two test files of one name stop a run of the whole list): each route, the pairing rule (0 pair across sets in 200 simulated pairs; a repeat every fifth), two persons kept apart, undo, reset keeps the old file.

## Page: web/js/tune.js, web/css/tune.css, the top bar entry "Tune"
The panel has three states (before 30 counted picks, not applied, on), one plain line each (the one stated exception to "labels are names"); the switch "My taste on my screens" under the count; "Matches my picks" against "before tuning"; "My screens" with each score before and mine; "Counts more for me" and "Counts less for me" in the rule's plain sentence, as multiples of the tool's weight; the panel shows no goal of 200, no house figures and no example; the repeat line stands in the list of weights.
Also on the page: each tile takes the shape of its design; a "House" line with the count of house picks; a moved weight shows house then mine; "Not applied yet" with the reason while the person's weights are not usable (the moved weights, the example and the switch are hidden then); key W opens every weight (tool, house, mine).

## Constants (one home each)
- 30 picks before the first fit; 200 picks for "settled": server/taste.py
- a repeat every fifth pair; any-pair every second: server/taste.py
- strength threshold 0.90; penalty grid, temperature grid, weight range (a quarter to four times), gain cap (3, and half of the fault loss), curve power range: engine/taste.py
- usable needs agreement.mine of 0.5 plus one standard error (the coin level, USABLE_AGREEMENT 0.5), beside the other checks of `usable`: engine/taste.py

## Risks
- Fitted weights pick as a person does 64 of 100 on mixed pairs of designs; comparable pairs may lift it; the page shows the figure.
- The repository ships its own made-up seed pictures only.
