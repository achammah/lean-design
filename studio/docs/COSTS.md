# What one assessed screen costs, and what a credit pays

Measured from the 66 saved readings that carry a cost (`data/assessments/*/result.json`, field `cost`, in US dollars).

## Cost of one screen

| Screen | Cost in USD | What it is |
|---|---|---|
| Cheapest | 0.0085 | the lowest of the 66 readings |
| Light (under 30 parts, 23 readings) | 0.018 | the middle reading of that group |
| Lower quarter | 0.023 | one reading in four costs less |
| Middle | 0.044 | half of the readings cost less |
| Upper quarter | 0.061 | one reading in four costs more |
| Dense (60 parts or more, 27 readings) | 0.0605 | the middle reading of that group |
| Costliest | 0.1775 | the highest of the 66 readings |
| Mean | 0.050 | the sum divided by 66 |

The cost follows the number of parts on the screen: the tool asks the decision model one question per part, then the questions on the rules.
The figure is computed from the tokens sent, at the price written in `engine/vision.py` (`DOLLARS_PER_INPUT_TOKEN`). Each figure above is the tool's own estimate from the tokens, not the bill of the model provider.

## The 10 screens of a visitor

A visitor who uses all 10 screens costs the house key about 0.44 USD at the middle cost, and about 0.61 USD on dense screens.

## What a credit is

A credit is money, never a count of screens. Each reading subtracts its real cost from the balance, so a light screen costs less than a dense one.
The price of a pack is the model cost plus the payment fee, each on its own line. No margin is added.

## The payment fee

Stripe's public price page for Belgium (stripe.com/en-be/pricing) gives 1.5% + €0.25 for a standard card of the European Economic Area, 2.5% + €0.25 for a UK card, 2.8% + €0.25 for a premium card of the European Economic Area. Another country of the account has another page.

The fixed €0.25 weighs on a small pack:

| Pack | Fee on a standard European card | Share of the pack |
|---|---|---|
| €5 | €0.33 | 6.5% |
| €10 | €0.40 | 4.0% |
| €20 | €0.55 | 2.8% |
| €50 | €1.00 | 2.0% |

A pack of 10 in the model's currency pays about 227 middle screens, or about 165 dense ones.

## What the figures depend on

- The token price is the one written in `engine/vision.py`; it is not compared with the provider's bill.
- The country of the Stripe account sets the fee lines.
- The model cost is in US dollars and the fee in euros: the page shows both.
- Under €10 the fee takes more than 4% of a pack.
