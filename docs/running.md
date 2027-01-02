# Running the apps

You need [Doom](https://github.com/doom-lang/doom/blob/main/docs/getting-started.md) on your path. Each app has its own folder and its own port.

| App | Commands, in its folder | Then |
| --- | --- | --- |
| [Ledger](../ledger) | `doom build`<br />`doom run ledger.doomed --db ledger.db` | <http://localhost:8081/> |
| [Helpdesk](../helpdesk#run-it) | `doom build`<br />`doom run helpdesk.doomed --db helpdesk.db --mail-folder mail --input owner=ann@example.com` | <http://localhost:8082/> |
| [Watchtower](../watchtower#run-it) | `doom build`<br />`doom run watchtower.doomed --db watchtower.db`, with two secrets | <http://localhost:8085/> |
| [Pulse](../pulse) | `doom build`<br />`doom run pulse.doomed --db pulse.db` | exit code 0 or 3 |
| [Skies](../skies) | `doom build`<br />`doom run skies.doomed` | <http://localhost:8083/> |

## If a port is taken

Another program on your computer may already use the port:

```console
$ doom run skies.doomed
DOOMED[R050]: the server could not listen on this address and port, because another program does (execution stopped, fail-closed)
```

Choose another number, such as 9000, and write it in two places of the app: in `http.serve` in its `Doomfile`, and in
`http.serve("...")` behind `needs` in `src/main.doom`. Then run `doom build` again. If you forget one of the two, it does not build,
because the source may not take more than the `Doomfile` allows ([B011](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b011)).

To attack the apps while your own ones run, give the copies other ports: `python attack.py --ports 18081 18082 18085`. You need Python 3.

## Test them

```sh
cd ledger
doom test       # the tests of the app
doom prove      # what cannot fail, whoever types what
doom review     # all that a person has to look at before trusting it
```

There are 59 tests in the apps. Some run a hundred times with values that Doom makes up, and functions with a contract are tried without a test.

## What else is in the repository

| | |
| --- | --- |
| `vendor/ui` in four of the apps | [the library for pages](https://github.com/doom-lang/doom/blob/main/docs/ui.md) that comes with Doom: layout, forms, tables and charts. The `Doomfile` pins its hash, and a changed copy does not build ([B015](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b015)). Colours and type of each app are in its `src/look.doom` |
| [`attack.py`](../attack.py) | the attacks |
| [`art`](../art) | what draws the pictures and takes the screenshots |

These are the apps for Doom 0.2. They do not read a database of the ones for 0.1, so begin with a new file. Do not put real customers into them yet.
