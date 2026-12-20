# Call Sheet Scene Continuity

Check a synthetic shooting schedule for costume and prop state discontinuities between adjoining scenes.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Each scene needs a unique `id`, a unique positive `story_order`, and `start` and `end` objects. Either state object can contain `costumes` and `props`, each a map from an item name to a nonempty state description. Item names and descriptions are case sensitive.

The checker follows story order even when input rows follow shooting order. It compares one scene's ending state with the next scene's opening state. An item tracked on only one side is reported as untracked. An optional `reset_before` reason on the arriving scene marks an intentional break in continuity.

## Report field `review_scenes`

List incoming scenes with mismatches or incomplete tracking, respecting resets. Input files support UTF-8 with or without a byte order mark.
