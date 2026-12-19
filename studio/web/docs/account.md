# Accounts

An account keeps your own systems, layouts and rules on the studio, so you find them on any browser. Signing in is optional. Without it the studio works as before.

Your Tune picks, tunings and corrections are kept in your account too. Picks made before you signed in move to it when it holds no Tune work yet. Otherwise your account's work stays and nothing is merged. Screens you read before you signed in move to your account at sign-in. Your 12 newest readings are kept in your account; older ones stay until the studio is updated.

## Who is signed in

```bash
curl -s http://127.0.0.1:8620/api/account
```

```json answer
{"account": null}
```

With an account the answer holds `id`, `email` and `name`, and `enabled` is true.

## Sign in and sign up

The studio sends your email and password to the sign-in service and never keeps the password. The answer gives your browser one cookie, `studio_account`. It is HttpOnly and SameSite=Lax, and Secure on https. No token is ever sent to the page.

```bash
curl -s -c account.txt -X POST http://127.0.0.1:8620/api/account/sign-in -H "Content-Type: application/json" -d '{"email": "you@example.com", "password": "your-password"}'
```

```json answer
{"error": "Accounts are not set up on this studio."}
```

Create an account with `POST /api/account/sign-up` and the fields `name`, `email` and `password`.

```bash
curl -s -c account.txt -X POST http://127.0.0.1:8620/api/account/sign-up -H "Content-Type: application/json" -d '{"name": "You", "email": "you@example.com", "password": "your-password"}'
```

```json answer
{"error": "Accounts are not set up on this studio."}
```

A refusal is one plain sentence in `error`.

| Status | Sentence |
| --- | --- |
| 401 | That email or password is not right. |
| 409 | An account with this email exists already. Sign in instead. |
| 400 | The password is too short. Use a longer one. |
| 503 | The sign-in service did not answer. Try again. |

## Sign out

```bash
curl -s -b account.txt -c account.txt -X POST http://127.0.0.1:8620/api/account/sign-out
```

```json answer
{"account": null}
```

The cookie is removed and the studio forgets your token.

## In the page

The button before the repository mark opens a window with the tabs Sign in and Create account. Signed in, the button shows your name, and a press shows Sign out.

## Set it up

Two environment names turn it on: `NEON_AUTH_BASE_URL` for the sign-in service and `NEON_DATA_API_URL` for the database. Neither is a secret. With both unset the studio answers as before.

Next: [Access](#/docs/access) for the token of a shared studio.
