# Credits

Credits pay for readings once your free readings are used. The studio sells them at cost and adds nothing: credits pay the model at its own price. You need an account to buy or spend credits.

## What pays for a reading

1. Your own model key, if you saved one. Nothing is charged.
2. Your 10 free readings.
3. Your credits. A reading starts when the balance is at least 0.05 USD. When it ends, the real cost of the model is taken from the balance. A reading that fails costs nothing.

With no credits and no key the studio answers 402: "Add credits or your own model key to read more screens."

## The packs

You can buy 5, 10 or 20 USD of credits. The price is itemised so that after Stripe's fee the studio receives exactly the credits. For 10 USD it reads: credits 10.00, Stripe's fee 0.61, total 10.61.

```bash
curl -s http://127.0.0.1:8620/api/credits
```

```json answer
{"error": "Sign in to do this."}
```

When you are signed in the answer holds `balance` in millionths of a dollar, `balance_usd`, `payments`, the last 20 `events`, and the `packs`.

## Buy

Open the Account window, press a pack and pay on the Stripe page. Credits appear when you return from the payment page. There is no waiting and no webhook.

```bash
curl -s -X POST http://127.0.0.1:8620/api/credits/checkout -H "Content-Type: application/json" -d '{"pack": 10}'
```

```json answer
{"error": "Sign in to do this."}
```

The answer holds `url`, the Stripe page to go to. With no Stripe key on the studio the answer is 503: "Payments are not set up on this studio yet."

## Confirm

When you return from Stripe the page confirms the payment with the session in the address. The studio asks Stripe for that session. It adds the credits only when the session is paid, belongs to your account and matches the price of its pack. A second confirm adds nothing.

```bash
curl -s -X POST http://127.0.0.1:8620/api/credits/confirm -H "Content-Type: application/json" -d '{"session": "cs_test_example"}'
```

```json answer
{"error": "Sign in to do this."}
```

## Turn payments on

The operator puts the Stripe secret key in `stripe-test.key` in `~/.lean-design` (or `LEAN_KEYS_DIR`), or names a file in `STRIPE_KEY_FILE`, or sets `STRIPE_SECRET_KEY`. The fee comes from `STRIPE_FEE_PERCENT` (2.9) and `STRIPE_FEE_FIXED_USD` (0.30). See [Accounts](#/docs/account) and [Public mode](#/docs/public).
