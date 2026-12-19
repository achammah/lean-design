# Your Gemini key

A reading uses a Gemini model, and it needs a key. Each person can use their own key. Nobody on a shared studio uses the key of someone else.

## Which key a call uses

The studio takes the first of these that exists:

1. The header `X-Gemini-Key` of this one call. It is never kept.
2. The key this person saved in the studio.
3. The key of the studio itself: `GEMINI_API_KEY`, or the key file.

With none of them, a reading answers 402 before it does any work.

```json
{"error": "No Gemini key. Save your own key with PUT /api/key, or send it in the header X-Gemini-Key.", "need": "key"}
```

The demo engine needs no key.

## See what exists

```bash
curl -s http://127.0.0.1:8620/api/key
```

```json answer
{"own": false, "studio": false, "since": null}
```

`own` says that you saved a key. `studio` says that the studio has a key of its own. `since` is the day you saved yours.

## Save your key

The studio tries the key with the smallest request it can make: one short text and one yes or no question. It saves the key only when the model answers. A key that is refused gets 400 and is not kept.

```bash
curl -s -X PUT http://127.0.0.1:8620/api/key -H "Content-Type: application/json" -d '{"key": "AIzaSyYOUR-KEY-GOES-HERE-0123456789"}'
```

```json answer
{"own": true, "studio": false, "since": "..."}
```

The answer never holds the key. If Gemini cannot be reached, the answer is 502 and nothing is saved.

## Remove it

```bash
curl -s -X DELETE http://127.0.0.1:8620/api/key
```

```json answer
{"own": false}
```

## Send a key with one call

A program or an agent can send the key with each call. The studio does not keep it.

```bash
curl -s -H "X-Gemini-Key: AIzaSyYOUR-KEY-GOES-HERE-0123456789" -F file=@screen.png http://127.0.0.1:8620/api/assess
```

```json answer
{"score": 65.9, "...": "..."}
```

For Claude Code, add the header to the connection:

```sh
claude mcp add --transport http lean-design http://127.0.0.1:8620/mcp --header "X-Gemini-Key: $GEMINI_API_KEY"
```

## On a shared studio

With `LEAN_TOKEN` set, the first save gives your browser a random cookie, `lean_person`. It is HttpOnly and SameSite=Strict. Your key is stored in a file named by a hash of that cookie, so another browser cannot reach it.

```bash token
curl -s -c person.txt -X PUT http://127.0.0.1:8620/api/key -H "Authorization: Bearer $LEAN_TOKEN" -H "Content-Type: application/json" -d '{"key": "AIzaSyYOUR-KEY-GOES-HERE-0123456789"}'
```

```json answer
{"own": true}
```

An agent on a shared studio sends the header and does not use the cookie.

## Where it is kept

- On your own machine, one file: `data/keys/own.key`. On a shared studio, one file for each browser.
- The folder is readable only by the studio's user, and so is each file.
- A key is never in an answer, an error, a log or the list of calls. Any text that would hold it is cleaned before it leaves the server.

Next: [Access](#/docs/access) for the token and the session cookie.
