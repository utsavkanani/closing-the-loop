# Reviews

The reports behind [`worked-example.md`](../worked-example.md), as the
reviewers wrote them. Each reviewer was an agent given the files and
their purpose, and not the author's view of them. The reports were saved
by the reviewers themselves. Absolute paths and names were removed and
nothing else was edited, so some line numbers they cite have since moved.

| File | Who | What it read |
|---|---|---|
| [`round-1-code-critic.md`](round-1-code-critic.md) | `code-critic` | The first version of the hook (12 tests) |
| [`round-1-reliability-critic.md`](round-1-reliability-critic.md) | `reliability-critic` | The same version, in parallel |
| [`round-2-cold-reader.md`](round-2-cold-reader.md) | A third reviewer with no history | The hook after round 1 (24 tests), and every document |
| [`outer-first-time-user.md`](outer-first-time-user.md) | `outside-reader` | The README, followed step by step in an empty project |

A fifth reader, an engineering manager with ten minutes, also read the
repository. That report is not published here. Its main findings are in
the outer loop table of [`worked-example.md`](../worked-example.md).

## Run the probes

Each `*-probe.py` is the script a reviewer used, changed only to take the
hook's path as an argument and to work in a temporary folder.

```sh
python3 docs/reviews/round-1-code-critic-probe.py hooks/guard_fixtures.py
python3 docs/reviews/round-1-reliability-critic-probe.py hooks/guard_fixtures.py
python3 docs/reviews/round-2-cold-reader-probe.py hooks/guard_fixtures.py
```

A line that starts with `2`, or shows `exit 2`, is an edit the hook
blocked. To see what each reviewer saw, check out the version they
reviewed and run the same script. Both are tagged:

```sh
git checkout round-1-reviewed   # the first version, 12 tests
git checkout round-2-reviewed   # after round 1, 24 tests
```

Those two commits hold the hook's folder as it was. They were committed
from saved copies on the day the rest was written, so their dates do not
show when each version was made.

Against the current hook a few inputs are still allowed, on purpose: a
path that does not exist yet, input that is not the expected JSON, a
tool name that is not a tool, and creating a second guard list in a
subfolder (which no longer switches the first one off). The last line of
the round 2 probe shows an edit going through after the script itself,
not the hook, has emptied the guard list.

## What these reports are not

They are reviews by agents on the same family of model as the author,
from prompts the author wrote. They are independent in context, not in
kind. [`worked-example.md`](../worked-example.md) says what that does and
does not buy.
