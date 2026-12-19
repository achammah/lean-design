# Teams

A team shares one copy of its rules and layouts. You make a team, send members a link, and everyone in the team sees what one of you saves. Signing in is needed. Teams need the account database.

## What a team shares

When a team is active, your rules, your layout systems and their layouts are the team's. What a member saves, the others see after a reload. A copy of a rule that a member edits shows as "yours" for each member.

Everything else stays yours alone: your credits, your tokens, your key and your readings. Shared readings are not part of teams yet. A picture and its reading stay with the person who made it.

Choose where you work with "Working in" in the account window: "Personal" or one of your teams. With "Personal" nothing changes.

## In the page

Open the account window (the button before the repository mark). The section Teams has:

- Working in: Personal, or a team. The button in the bar shows the team's name while one is active.
- New team: type a name and press the button. You are its owner and a member, and it becomes active.
- The members of the active team. The owner sees Remove beside each member and Invite link. A member sees Leave.
- Invite link: makes a link and copies it. Give it to the member yourself: the studio sends no email. A link ends after 14 days, or when you press Stop.
- Delete team: the owner presses it twice. The team and what it shares are gone.

A member opens the link, signs in if needed, and presses Join this team. The team becomes active for them.

When the owner removes you, the studio takes you back to "Personal" and says so in one line.

## The routes

Every route needs a signed-in person. Without one the answer is 401 with one sentence.

```bash
curl -s http://127.0.0.1:8620/api/teams
```

```json answer
{"error": "Sign in to do this."}
```

A signed-in person gets `{"teams": [{"id", "name", "role", "members"}], "active", "lost"}`. `lost` holds one sentence when the active team is no longer yours, and the cookie is cleared.

```bash
curl -s -X POST http://127.0.0.1:8620/api/teams -H "Content-Type: application/json" -d '{"name": "Studio team"}'
```

```json answer
{"error": "Sign in to do this."}
```

```bash
curl -s http://127.0.0.1:8620/api/teams/team-id
```

```json answer
{"error": "Sign in to do this."}
```

```bash
curl -s -X POST http://127.0.0.1:8620/api/teams/team-id/invites
```

```json answer
{"error": "Sign in to do this."}
```

```bash
curl -s -X DELETE http://127.0.0.1:8620/api/teams/team-id/invites/invite-token
```

```json answer
{"error": "Sign in to do this."}
```

```bash
curl -s -X POST http://127.0.0.1:8620/api/teams/join -H "Content-Type: application/json" -d '{"token": "invite-token"}'
```

```json answer
{"error": "Sign in to do this."}
```

```bash
curl -s -X DELETE http://127.0.0.1:8620/api/teams/team-id/members/user-id
```

```json answer
{"error": "Sign in to do this."}
```

```bash
curl -s -X DELETE http://127.0.0.1:8620/api/teams/team-id
```

```json answer
{"error": "Sign in to do this."}
```

```bash
curl -s -X PUT http://127.0.0.1:8620/api/teams/active -H "Content-Type: application/json" -d '{"id": null}'
```

```json answer
{"error": "Sign in to do this."}
```

The invite answers `{"link", "ends"}`. The link is `<address of the studio>/#/join/<token>` and the token is 32 random characters. An unknown or ended link answers 404 "This invite link is not valid or has ended."

| Status | Sentence |
| --- | --- |
| 401 | Sign in to do this. |
| 403 | Only the owner of the team can do this. |
| 404 | There is no such team. |
| 400 | Give the team a name of 1 to 80 characters. |
| 400 | The owner cannot leave the team. Delete the team instead. |
| 409 | You are no longer in that team. You are back in Personal. |

## How it is kept

The studio keeps the teams in the account database, next to your own lines, and reaches it with your own sign-in. The database decides who is a member. The active team is in the cookie `studio_team`, which is HttpOnly and SameSite=Lax, and Secure on https.

Next: [Accounts](#/docs/account).
