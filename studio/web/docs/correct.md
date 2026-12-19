# Correct a reading

A person can correct a reading. They mark a fault on boxes of the picture and say which rule it breaks. They mark a listed change right or wrong, and type the score the design should get. In the studio, press Correct on the reading.

Corrections belong to one person and one reading. They are kept in the person's own folder. The reading's own record is never changed, and another person sees none of it.

## Read the corrections

```bash
curl -s http://127.0.0.1:8620/api/assessments/<id>/corrections
```

```json answer
{"tool": 65.9, "person": 65.9, "typed": null, "faults": [], "verdicts": {}, "...": "..."}
```

`tool` is the score of the reading. `person` is the score after the corrections. With none, the two are equal.

`tuned` lists the rules your corrections tune: `{id, from, to, because}`. Two points of faults marked on a rule raise your weight of it by one step. Two changes of it marked wrong lower it. A heavy fault counts 2, a clear one 1, a light one 0.5. Only your weights move. A copy of the rule in your account wins over this.

## Add a fault

Send the boxes in picture pixels: left, top, right, bottom. Say what is wrong, and give each rule with a weight of `light`, `clear`, `heavy` or `disqualifying`.

```bash
curl -s -X POST http://127.0.0.1:8620/api/assessments/<id>/corrections/faults -H "Content-Type: application/json" -d '{"boxes": [[100, 100, 400, 200]], "words": "too much text", "rules": [{"id": "TYPE-1", "weight": "heavy"}]}'
```

```json answer
{"id": "f1", "words": "too much text", "boxes": [[100.0, 100.0, 400.0, 200.0]], "...": "..."}
```

A box outside the picture, an unknown rule or an unknown weight gets a 400 with one plain sentence.

The price of a fault is in points of the score. A clear weight costs the weight of the rule in the library. Light costs half of it and heavy twice. Disqualifying costs as heavy and keeps the person's score at 79 or less while it stands. The engine turns that loss into points. The person's score is the tool's score, less the points of the faults, plus the points of the changes marked wrong.

To see a price before you save, ask for it.

```bash
curl -s -X POST http://127.0.0.1:8620/api/assessments/<id>/corrections/price -H "Content-Type: application/json" -d '{"rules": [{"id": "TYPE-1", "weight": "light"}]}'
```

## Remove a fault

```bash
curl -s -X DELETE http://127.0.0.1:8620/api/assessments/<id>/corrections/faults/f1
```

The score goes back to what it was before that fault.

## Mark a change

A listed change takes the verdict `right` or `wrong`. A wrong change gives its points back to the person's score. Send `null` to clear the verdict.

```bash
curl -s -X PUT http://127.0.0.1:8620/api/assessments/<id>/corrections/verdicts/2 -H "Content-Type: application/json" -d '{"verdict": "wrong"}'
```

## Type the score

```bash
curl -s -X PUT http://127.0.0.1:8620/api/assessments/<id>/corrections/score -H "Content-Type: application/json" -d '{"score": 40}'
```

A score outside 0 to 100 gets a 400. Send `null` to clear it. Send `why` to keep free words on the score, up to 1,000 characters. A field you leave out stays as it was.

```bash
curl -s -X PUT http://127.0.0.1:8620/api/assessments/<id>/corrections/score -H "Content-Type: application/json" -d '{"why": "too kind, the band of filters is cluttered"}'
```

## Propose rules

The studio's model proposes up to five rules for the boxes of a fault, the most likely first. Each comes with a sentence of at most 20 words. It says what in the marked part breaks the rule.

The answer is `{"rules": [{"id": "TYPE-1", "why": "..."}]}`. The model sees the marked part cut out, the whole picture small and your words. It uses the key of your call. Nothing is stored.

With no model key the list is empty and a `note` says to add one. The demo engine has no model, so its list is empty and the page shows only the search.

```bash
curl -s -X POST http://127.0.0.1:8620/api/assessments/<id>/corrections/propose -H "Content-Type: application/json" -d '{"boxes": [[100, 100, 400, 200]], "words": "too much text"}'
```

```json answer
{"rules": []}
```

## Collect the feedback

The export gives one line for each reading and person who corrected something. A line holds the day, the version, the tool's score, the typed score, the words and the faults with their rules and weights. It holds no picture and no box. With a token set, the call needs it.

```bash
curl -s http://127.0.0.1:8620/api/feedback
```
