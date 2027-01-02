<p align="center">
  <a href="https://doom-lang.com/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="art/head.jpg" /><img src="art/head.webp" alt="Five working apps. No security code. All of them in Doom, the programming language with built-in security." width="100%" /></picture></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/apps-5-1b7c83?style=flat-square&labelColor=24292f" alt="Five apps" />
  <a href="#attack-them"><img src="https://img.shields.io/badge/attacks_stopped-58_of_58-2ea043?style=flat-square&labelColor=24292f" alt="58 of 58 attacks stopped" /></a>
  <a href="https://github.com/doom-lang/doom/releases"><img src="https://img.shields.io/badge/for_Doom-0.2-1f6feb?style=flat-square&labelColor=24292f" alt="For Doom 0.2" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-57606a?style=flat-square&labelColor=24292f" alt="Apache 2.0 license" /></a>
</p>

**Five working programs in [Doom](https://github.com/doom-lang/doom), the programming language with built-in security, and a script that attacks them.**
Accounts, money, files of strangers, live pages, tools for AI agents: the places where programs usually break. About 1,800 lines together, without the tests.

## Start

[Install Doom](https://github.com/doom-lang/doom/blob/main/docs/getting-started.md), then:

```sh
git clone https://github.com/doom-lang/doom-apps
cd doom-apps/ledger
doom build
doom run ledger.doomed --db ledger.db        # http://localhost:8081
```

[Running the apps](docs/running.md) has the commands for the other four, and what to do if a port is taken.

## How it works

A program in Doom reaches nothing by itself. Its `Doomfile` lists the ports, files, servers and secrets, and that is all there is:

<img src="art/overview.svg" alt="What each app may touch: ports, databases, files, other servers and secrets" width="100%" />

## What is in it

| | |
| --- | --- |
| <a href="ledger"><img src="screenshots/ledger-home.png" alt="Ledger: a list of invoices, open and paid, and what is still open" width="420" /></a> | **[Ledger](ledger)**<br />Invoices for many people: accounts with a second factor, lines, tax, a report with charts, a table for the tax adviser. Everybody sees only their own books. |
| <a href="helpdesk"><img src="screenshots/helpdesk-ticket.png" alt="Helpdesk: a ticket with the answer of the staff" width="420" /></a> | **[Helpdesk](helpdesk)**<br />Anybody opens a ticket, with a picture, and gets a private link. The staff joins by invitation, and answers appear on both sides without a reload. |
| <a href="watchtower"><img src="screenshots/watchtower.png" alt="Watchtower: six suspects, attacks in each hour, and what they tried" width="420" /></a> | **[Watchtower](watchtower)**<br />Reads the log of a web server while it grows, and says who attacked it, and how: to people, to programs and to AI agents. |
| <a href="pulse"><img src="art/pulse-run.svg" alt="Pulse: one run with all sites up, and one that ends with exit code 3" width="420" /></a> | **[Pulse](pulse)**<br />Checks after a deployment that your sites answer, say what they should, and are as fast as usual. |
| <a href="skies"><img src="screenshots/skies.png" alt="Skies: the weather in Lisbon now, and a curve for the next 24 hours" width="420" /></a> | **[Skies](skies)**<br />The weather now, in 24 hours and in seven days, for any city, from a public service. |

Each folder has a README with a flowchart of where Doom steps in, and with ways to try to break the app.

### Attack them

```console
$ python attack.py
...
  stopped Bob opens the invoice of Ann                              404, as if it did not exist
  stopped another site calls a tool from a browser                  403
  stopped ledger forgets whose invoice it is                        does not build: B035
...
58 of 58 attacks stopped
```

It starts Ledger, Helpdesk and Watchtower with empty databases and attacks them from outside. Then it plants 18 well-known mistakes in the source, one at a
time, and tries to build each. At last it changes one word in a sealed program. It works on a copy, so your data stays as it is.

<img src="art/attacks.svg" alt="58 of 58 attacks stopped: 39 from outside, 18 planted in the source, 1 forged" width="100%" />

## Learn more

- [Build one yourself](https://github.com/doom-lang/doom-guides): seven guides, from a first page to a server of your own
- [`ui`](https://doom-lang.com/docs/ui), the library behind the pages of four of them
- [setup-doom](https://github.com/doom-lang/setup-doom), to check an app of yours on every push
- [The knowledge base](https://github.com/doom-lang/doom-knowledge), for the agent that writes it

The weather in Skies comes from [Open-Meteo.com](https://open-meteo.com/). Broke one of them?
[Say how](https://github.com/doom-lang/doom-apps/issues), or [in private](https://github.com/doom-lang/doom/security/advisories/new) if it is a way around a
guarantee of Doom.

<!-- more of doom: doom-lang/art/more.py writes this part -->

## More of Doom

<p>
  <a href="https://github.com/doom-lang/doom"><img src="https://raw.githubusercontent.com/doom-lang/doom-lang/main/art/repositories/doom.svg" alt="doom: the language" width="246" /></a>
  <a href="https://github.com/doom-lang/doom-apps"><img src="https://raw.githubusercontent.com/doom-lang/doom-lang/main/art/repositories/doom-apps.svg" alt="doom-apps: five working apps" width="246" /></a>
  <a href="https://github.com/doom-lang/doom-guides"><img src="https://raw.githubusercontent.com/doom-lang/doom-lang/main/art/repositories/doom-guides.svg" alt="doom-guides: seven guides" width="246" /></a>
  <a href="https://github.com/doom-lang/doom-knowledge"><img src="https://raw.githubusercontent.com/doom-lang/doom-lang/main/art/repositories/doom-knowledge.svg" alt="doom-knowledge: notes for agents, in Obsidian" width="246" /></a>
  <a href="https://github.com/doom-lang/setup-doom"><img src="https://raw.githubusercontent.com/doom-lang/doom-lang/main/art/repositories/setup-doom.svg" alt="setup-doom: a GitHub Action" width="246" /></a>
  <a href="https://github.com/doom-lang/doom-audit"><img src="https://raw.githubusercontent.com/doom-lang/doom-lang/main/art/repositories/doom-audit.svg" alt="doom-audit: checks any app for known flaws" width="246" /></a>
</p>

<p>
  <a href="https://doom-lang.com/"><img src="https://img.shields.io/badge/Website-doom--lang.com-2f8034?style=flat-square&labelColor=24292f&logo=googlechrome&logoColor=white" alt="Website: doom-lang.com" height="24" /></a>
  <a href="https://doom-lang.com/docs/"><img src="https://img.shields.io/badge/Docs-doom--lang.com/docs-0a7ea4?style=flat-square&labelColor=24292f&logo=readthedocs&logoColor=white" alt="Documentation: doom-lang.com/docs" height="24" /></a>
  <a href="https://www.youtube.com/@Doom-lang"><img src="https://img.shields.io/badge/YouTube-@Doom--lang-ff0033?style=flat-square&labelColor=24292f&logo=youtube&logoColor=white" alt="YouTube: @Doom-lang" height="24" /></a>
  <a href="https://x.com/doom_lang"><img src="https://img.shields.io/badge/X-@doom__lang-536471?style=flat-square&labelColor=24292f&logo=x&logoColor=white" alt="X: @doom_lang" height="24" /></a>
  <a href="https://www.instagram.com/doom.lang/"><img src="https://img.shields.io/badge/Instagram-@doom.lang-d62976?style=flat-square&labelColor=24292f&logo=instagram&logoColor=white" alt="Instagram: @doom.lang" height="24" /></a>
</p>

### Developed by Anahat Mudgal

<p>
  <a href="https://anahatmudgal.com"><img src="https://img.shields.io/badge/Portfolio-anahatmudgal.com-796eb3?style=flat-square&labelColor=24292f&logo=googlechrome&logoColor=white" alt="Portfolio: anahatmudgal.com" height="24" /></a>
  <a href="https://github.com/AnahatM"><img src="https://img.shields.io/badge/GitHub-AnahatM-1f6feb?style=flat-square&labelColor=24292f&logo=github&logoColor=white" alt="GitHub: AnahatM" height="24" /></a>
</p>

### Licence and name

[Apache License 2.0](LICENSE). Doom is an early preview and has not been audited.

<sub>*Doom* is used in its old sense of a judgment. This project is not affiliated with, sponsored by or endorsed by id Software, ZeniMax Media or Microsoft.
DOOM is a registered trademark of its owner for video games. The project uses the ordinary English word and does not use the game's logo, artwork, file formats
or terminology.</sub>

<!-- end of more of doom -->
