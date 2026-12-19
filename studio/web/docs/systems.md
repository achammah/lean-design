# Systems

An atomic system is a set of part types: atoms, molecules, organisms, templates and pages. When the studio names the parts of a screen, it picks from the types of the chosen system.

## Two kinds of system

- `lean` is built in and read only. It holds the types the studio learned from real screens.
- Your own system holds the types you add. It can stand alone, or extend `lean` and add to it.

## List the systems

```bash
curl -s http://127.0.0.1:8620/api/systems
```

```json answer
{"systems": [{"slug": "lean", "name": "Lean", "extends": null, "readonly": true, "types": 1941}]}
```

## Read one system

The answer counts the types at each of the five levels.

```bash
curl -s http://127.0.0.1:8620/api/systems/lean
```

```json answer
{"slug": "lean", "name": "Lean", "extends": null, "readonly": true,
 "levels": [{"level": "atom", "count": 84}, {"level": "molecule", "count": 687}, {"level": "organism", "count": 842}, {"level": "template", "count": 187}, {"level": "page", "count": 141}],
 "total": 1941}
```

## Make your own

Give a name. The slug is made from it, or you send `slug`. Send `extends` to build on another system.

```bash
curl -s http://127.0.0.1:8620/api/systems -H "Content-Type: application/json" -d '{"name": "Acme UI", "extends": "lean"}'
```

```json answer
{"slug": "acme-ui", "name": "Acme UI", "extends": "lean", "types": []}
```

A slug is 1 to 40 small letters, digits and dashes. It is also the file name, so nothing else is accepted. A name that exists gets 409. `lean` cannot be made or changed.

## Use a system in an assessment

Name it when you send the picture.

```sh
curl -s -F file=@screen.png "http://127.0.0.1:8620/api/assess?system=acme-ui"
```

The types of that system join the question the studio asks when it names the parts. A person's own type can then name a part the built-in types miss.

You can also set a default system with `PUT /api/settings`.

```bash
curl -s -X PUT http://127.0.0.1:8620/api/settings -H "Content-Type: application/json" -d '{"system": "acme-ui"}'
```

```json answer
{"names_model": "gemini-decision-2", "writer": null, "system": "acme-ui"}
```

Settings hold the names of models and the default system. Keys are never set here: they come from the environment.

```bash
curl -s http://127.0.0.1:8620/api/settings
```

```json answer
{"system": "acme-ui", "names_model": "gemini-decision-2"}
```

Put the default back to `lean`.

```bash
curl -s -X PUT http://127.0.0.1:8620/api/settings -H "Content-Type: application/json" -d '{"system": "lean"}'
```

```json answer
{"system": "lean"}
```

## Next

Add types to your system: [Types](#/docs/types).
