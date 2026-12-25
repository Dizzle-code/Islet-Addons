# Islet Add-ons

The community add-ons for [Islet](https://github.com/Dizzle-code/Islet), a Dynamic Island for the Mac.
Everything in `addons` appears in Islet under **Add-on Store**.

## Submit your own

1. Fork this repository and create a folder `addons/your-add-on` with an `addon.json` and a `main.js`.
2. Try it: in Islet open **Add-on Store**, choose **Install from Folder…** and pick your folder. Then switch
   the add-on on. After a change, install the folder again. Mistakes are shown on the add-on's page.
3. Run `python3 tools/check.py`, then open a pull request.

Every pull request is read by a person before it is merged. A few minutes later it is in the store.

## addon.json

```json
{
  "api": 1,
  "name": "Coffee Machine",
  "summary": "One sentence about what it shows.",
  "author": "your GitHub name",
  "version": 1,
  "icon": "cup.and.saucer.fill",
  "refreshMinutes": 5,
  "hosts": ["api.example.com"],
  "settings": [
    { "key": "size", "title": "Cup size", "type": "number", "default": 2 }
  ]
}
```

- `icon`: the name of an [SF Symbol](https://developer.apple.com/sf-symbols/) that macOS 14 has
- `refreshMinutes`: how often `refresh` runs, 1 to 1440. Please be kind to free services
- `hosts`: the only servers the script can ask, by HTTPS. Users see this list before installing
- `settings`: `type` is `text`, `number`, `toggle` or `address`. An `address` is a device in the user's own
  network; the script may ask what is entered there, also by HTTP
- `version`: raise it by one with every change, otherwise nobody is offered the update

Settings are not stored encrypted, so do not ask for passwords or secret keys.

## main.js

One function named `refresh`. It gets `islet` and returns what to show. Every field is optional.

```js
async function refresh(islet) {
  const cups = await islet.fetchJSON("https://api.example.com/cups?size=" + islet.settings.size);
  return {
    title: "Kitchen",          // instead of the add-on's name
    status: "3 cups left",     // short, also for the closed island
    value: "72°",              // drawn large, up to 12 characters
    progress: 0.4,             // 0 to 1, drawn as a ring around value
    chart: [3, 5, 2, 8],       // drawn as bars, up to 60
    rows: [{ label: "Water", value: "Low", alert: true }], // up to 6
    live: true,                // something is running, widens the closed island
    level: "normal",           // "done" turns the island green, "error" red
  };
}
```

- `islet.settings`: the user's settings by `key`
- `islet.fetchText(url)` and `islet.fetchJSON(url)`: GET requests, at most 10 per run and 2 MB each
- A `done` or `error` is shown once, until `title`, `status` or `level` changes
- A run may take 25 seconds and starts from scratch, nothing is remembered in between

There is no DOM, no `require`, no timers and no way to files or programs. That is on purpose: scripts run in a
process of their own and can only do what is described here.

## License

MIT, for the add-ons as well.
