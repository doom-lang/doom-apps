<p align="center">
  <img src="art/banner.svg" alt="Doom: five apps, no security code" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/doom-lang/doom"><img src="https://raw.githubusercontent.com/doom-lang/doom/main/docs/assets/judged.svg" alt="Judged by Doom" height="20" /></a>
  <img src="https://img.shields.io/badge/attacks_stopped-58_of_58-b4ff00?style=flat-square&labelColor=04140b" alt="58 of 58 attacks stopped" />
  <img src="https://img.shields.io/badge/apps-5-b4ff00?style=flat-square&labelColor=04140b" alt="Five apps" />
  <img src="https://img.shields.io/badge/Doom-0.2-b4ff00?style=flat-square&labelColor=04140b" alt="For Doom 0.2" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-b4ff00?style=flat-square&labelColor=04140b" alt="Apache 2.0 license" /></a>
</p>

<p align="center">
  <a href="https://doom-lang.com/"><img src="https://img.shields.io/badge/Try_Doom_in_your_browser-b4ff00?style=for-the-badge" alt="Try Doom in your browser" /></a>
  <a href="https://github.com/doom-lang/doom"><img src="https://img.shields.io/badge/The_language-2f8034?style=for-the-badge" alt="The language" /></a>
  <a href="#run-them"><img src="https://img.shields.io/badge/Run_them-1d4f27?style=for-the-badge" alt="Run them" /></a>
  <a href="#attack-them"><img src="https://img.shields.io/badge/Attack_them-04140b?style=for-the-badge" alt="Attack them" /></a>
</p>

**Five working programs in [Doom](https://github.com/doom-lang/doom), a programming language with built-in security, and a script that
attacks them.** Accounts, money, files of strangers, live pages, tools for AI agents: the places where programs usually break. About 1,800
lines together, without the tests. All they build on comes with Doom.

> [!NOTE]
> Doom 0.2 is an early preview and has not been audited. Learn from these apps, and do not put real customers into them yet.

## The apps

| | |
| --- | --- |
| <a href="ledger"><img src="screenshots/ledger-home.png" alt="Ledger: a list of invoices, open and paid, and what is still open" width="420" /></a> | **[Ledger](ledger)**<br />Invoices for many people: accounts with a second factor, lines, tax, a report with charts, a table for the tax adviser. Everybody sees only their own books. |
| <a href="helpdesk"><img src="screenshots/helpdesk-ticket.png" alt="Helpdesk: a ticket with the answer of the staff" width="420" /></a> | **[Helpdesk](helpdesk)**<br />Anybody opens a ticket, with a picture, and gets a private link. The staff joins by invitation, and answers appear on both sides without a reload. |
| <a href="watchtower"><img src="screenshots/watchtower.png" alt="Watchtower: six suspects, attacks in each hour, and what they tried" width="420" /></a> | **[Watchtower](watchtower)**<br />Reads the log of a web server while it grows, and says who attacked it, and how: to people, to programs and to AI agents. |
| <a href="pulse"><img src="art/pulse-run.svg" alt="Pulse: one run with all sites up, and one that ends with exit code 3" width="420" /></a> | **[Pulse](pulse)**<br />Checks after a deployment that your sites answer, say what they should, and are as fast as usual. |
| <a href="skies"><img src="screenshots/skies.png" alt="Skies: the weather in Lisbon now, and a curve for the next 24 hours" width="420" /></a> | **[Skies](skies)**<br />The weather now, in 24 hours and in seven days, for any city, from a public service. |

Each folder has a README with a flowchart of where Doom steps in, and with ways to try to break the app.

## What they may touch

A program in Doom reaches nothing by itself. Its `Doomfile` lists the ports, files, servers and secrets, and that is all there is.

<img src="art/overview.svg" alt="What each app may touch: ports, databases, files, other servers and secrets" width="100%" />

## Attack them

```sh
python attack.py
```

It starts Ledger, Helpdesk and Watchtower with empty databases and attacks them from outside. Then it plants 18 well-known mistakes in
the source, one at a time, and tries to build each. At last it changes one word in a sealed program.

<img src="art/attacks.svg" alt="58 of 58 attacks stopped: 39 from outside, 18 planted in the source, 1 forged" width="100%" />

```console
$ python attack.py
...
  stopped Bob opens the invoice of Ann                              404, as if it did not exist
  stopped somebody has the password of Ann, without her phone       403
  stopped a page that says it is a picture                          its first bytes say what it is
  stopped another site calls a tool from a browser                  403
  stopped ledger forgets whose invoice it is                        does not build: B035
  stopped pulse lets the visitor choose the server                  does not build: B020
...
58 of 58 attacks stopped
```

It works on a copy, so your data stays as it is. If the apps already run on your computer, give the copies other ports:
`python attack.py --ports 18081 18082 18085`. You need Python 3.

## Run them

You need `doom` on your path:

```sh
curl -fsSL https://raw.githubusercontent.com/doom-lang/doom/main/install.sh | sh    # macOS and Linux
irm https://raw.githubusercontent.com/doom-lang/doom/main/install.ps1 | iex         # Windows, in PowerShell
```

| App | Commands, in its folder | Then |
| --- | --- | --- |
| [Ledger](ledger) | `doom build`<br />`doom run ledger.doomed --db ledger.db` | <http://localhost:8081/> |
| [Helpdesk](helpdesk#run-it) | `doom build`<br />`doom run helpdesk.doomed --db helpdesk.db --mail-folder mail --input owner=ann@example.com` | <http://localhost:8082/> |
| [Watchtower](watchtower#run-it) | `doom build`<br />`doom run watchtower.doomed --db watchtower.db`, with two secrets | <http://localhost:8085/> |
| [Pulse](pulse) | `doom build`<br />`doom run pulse.doomed --db pulse.db` | exit code 0 or 3 |
| [Skies](skies) | `doom build`<br />`doom run skies.doomed` | <http://localhost:8083/> |

### If a port is taken

Another program on your computer may already use the port:

```console
$ doom run skies.doomed
DOOMED[R050]: the server could not listen on this address and port, because another program does (execution stopped, fail-closed)
```

Choose another number, such as 9000, and write it in two places of the app: in `http.serve` in its `Doomfile`, and in
`http.serve("...")` behind `needs` in `src/main.doom`. Then run `doom build` again. If you forget one of the two, it does not build,
because the source may not take more than the `Doomfile` allows ([B011](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b011)).

## Test them

```sh
cd ledger
doom test       # the tests of the app
doom prove      # what cannot fail, whoever types what
doom review     # all that a person has to look at before trusting it
```

There are 59 tests in the apps. Some run a hundred times with values that Doom makes up, and functions with a contract are tried without
a test.

## What is in here

| | |
| --- | --- |
| [`ledger`](ledger) [`helpdesk`](helpdesk) [`watchtower`](watchtower) [`pulse`](pulse) [`skies`](skies) | the apps |
| `vendor/ui` in four of them | [the library for pages](https://github.com/doom-lang/doom/blob/main/docs/ui.md) that comes with Doom: layout, forms, tables and charts. The `Doomfile` pins its hash, and a changed copy does not build ([B015](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b015)). Colours and type of each app are in its `src/look.doom` |
| [`attack.py`](attack.py) | the attacks |
| [`art`](art) | what draws the pictures and takes the screenshots |

These are the apps for Doom 0.2. They do not read a database of the ones for 0.1, so begin with a new file.

## Author

[Anahat Mudgal](https://github.com/AnahatM), [anahatmudgal.com](https://anahatmudgal.com)

## Licence and name

[Apache License 2.0](LICENSE). The weather comes from [Open-Meteo.com](https://open-meteo.com/).

*Doom* is used in its old sense of a judgment. This project is not affiliated with, sponsored by or endorsed by id Software,
ZeniMax Media or Microsoft. DOOM is a registered trademark of its owner for video games. The project uses the ordinary English
word and does not use the game's logo, artwork, file formats or terminology.
