# Access

The studio has two modes. It chooses by one setting: `LEAN_TOKEN`.

## On your machine: no token

Without `LEAN_TOKEN` the studio binds to `127.0.0.1` and answers only to the names `127.0.0.1`, `localhost` and `[::1]`.

It also refuses a call from a web page on another site. A browser sends an `Origin` header; if it is not the studio's own address, the call is refused. This stops a page you visit from reaching the studio on your machine.

```bash
curl -s -H "Origin: https://evil.example" http://127.0.0.1:8620/api/assessments
```

```json answer
{"error": "A page from another site may not call the studio. This call was refused."}
```

A program such as curl sends no `Origin` and is let in.

## Deployed: a token

With `LEAN_TOKEN` set, every `/api` and `/mcp` call needs the header `Authorization: Bearer <token>`. Only `/api/health` stays open, so a health check works.

```bash token
curl -s http://127.0.0.1:8620/api/assessments -H "Authorization: Bearer $LEAN_TOKEN"
```

```json answer
{"assessments": []}
```

Without the header the answer is 401.

```bash token
curl -s http://127.0.0.1:8620/api/assessments
```

```json answer
{"error": "This studio needs its token. Send the header 'Authorization: Bearer <token>'."}
```

Never open the studio to a network without a token.

## The session cookie

A browser page cannot add a header to a picture it loads. So the page signs in once. The studio then sets a cookie that counts as the header.

```bash token
curl -s -c cookies.txt -X POST http://127.0.0.1:8620/api/session -d "{\"token\": \"$LEAN_TOKEN\"}"
```

```json answer
{"ok": true, "locked": true}
```

The cookie is HttpOnly and SameSite=Strict. It holds a keyed hash, never the token. A wrong token gets 401.

```bash token
curl -s -b cookies.txt http://127.0.0.1:8620/api/session
```

```json answer
{"ok": true, "locked": true}
```

```bash token
curl -s -b cookies.txt -X DELETE http://127.0.0.1:8620/api/session
```

```json answer
{"ok": true}
```

## What is off

`GET /api/health` says what the studio runs without. Its `notes` list each missing part in a plain sentence: no Gemini key, no frame finder file, no Lean.

## What is never logged

- A key or a token never appears in an answer or a log. Every error text is cleaned before it leaves the server.
- The log of calls, `GET /api/log`, holds the call name, the id it was about and the time. It holds no picture and no text of a picture.
- The log lives in memory only and keeps the last 500 calls.

See [HTTP API](#/docs/api) for the log route.

## What the operator sees of a call

In public mode, with the operator token, `GET /api/operator/request` answers which address headers the app really receives on the name the call used. Without the token, or outside public mode, the route does not exist (404), like `GET /api/feedback` and `GET /api/log`. It counts as no reading.

The answer holds five fields.

- `names`: the header names of the call, sorted, lower case.
- `address_headers`: the values of `host`, `x-forwarded-for`, `x-forwarded-host`, `x-forwarded-proto`, `x-real-ip`, `forwarded`, `via`, `cf-connecting-ip` and `true-client-ip`. For `cf-ray` only true or false.
- `peer`: the address of the connection.
- `caller_address`: the address the limits use for this call.
- `public`: true or false.

The answer also holds `address_believed`, true when the app has an address for the call.

It never holds the value of `authorization`, `cookie`, `x-operator-token` or any header whose name holds token, key, secret or auth.

## What the operator sees of the host

With the operator token, `GET /api/operator/host` answers the facts of the host: memory, shared memory, processors, limits and versions.

`GET /api/operator/speed?workers=2&threads=1` sets the workers and the threads of a reading, when the engine has that setting. The two numbers go in the address.

`POST /api/operator/speed` does the same outside public mode. In public mode it answers 403, so use the GET.

The host answer also says, for each browser engine, whether its program exists on the disk.

With the token, the parameter `x` of a site reading takes switches for that one reading, for example `x=chromium`. Without the token it is ignored.

The switch `chromium` takes the picture with the second browser engine, to try it. Visitors get the first engine first.

The switch `inview` has no effect: every part of a tall picture gets the time it needs.

After a crash of the page process, the second try uses the second engine when it is installed, else the lighter way.

Without the token, both addresses answer 404, as if they did not exist.

## Calls through an edge that hides the address

The custom names sit behind a proxy that leaves a `via` header and does not pass the visitor's address. A header that names the visitor's address (`STUDIO_CLIENT_ADDRESS_HEADER`) is believed only when the call has no `via` header.
A call with a `via` header and no believed address has no address at all. The free readings and the 6 readings a minute are then counted for the person's cookie alone. The 60 an hour for the studio stays as it is.
A call with a believed address, or with no `via` header, is counted as before.
