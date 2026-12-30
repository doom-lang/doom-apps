# Helpdesk

<p>
  <a href="https://github.com/AnahatM/doom"><img src="https://raw.githubusercontent.com/AnahatM/doom/main/docs/assets/judged.svg" alt="Judged by Doom" height="20" /></a>
  <img src="https://img.shields.io/badge/may_touch-one_database,_port_8082,_one_secret-b4ff00?style=flat-square&labelColor=04140b" alt="May touch one database, port 8082 and one secret" />
</p>

**Anybody opens a ticket, without an account, and gets a private link to it.** The staff sees all tickets behind a log-in and answers.
The link is the key: it holds a random Id, so there is nothing to count through.

<img src="../screenshots/helpdesk-ticket.png" alt="A ticket with a question of Tom and the answer of the helpdesk" width="100%" />

## How it works

<img src="../art/helpdesk.svg" alt="How a ticket travels through Helpdesk, and the seven places where Doom steps in" width="100%" />

## Where Doom steps in

| The line in the source | In another language | In Doom | Rule |
| --- | --- | --- | --- |
| `let hash = password.hash(secret("STAFF_PASSWORD"))` | The password is in the source, or ends up on an error page | A secret may be hashed. On a page or in a table it does not compile, and a print shows `[REDACTED]` | [B030](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b030) |
| `let id = id.new()` | Ticket 41 is yours, so ticket 40 is worth a look | 122 random bits. Numbered tickets do not compile | [B042](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b042) |
| `match id.parse(kit.field(req.path, "ticket")) {` | Whatever stands in the address goes to the database | What is no `Id` never gets there | [B040](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b040) |
| `VALUES ({id}, {name}, {subject}, {now}, 0, 1)` | `'); DROP TABLE tickets; --` | It looks glued, and is bound as a value | [B020](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b020) |
| `<div class=\"say\"><b>{name}</b>` | The staff opens a ticket, and the script of a stranger runs in their browser | Escaped, and scripts are off for every page | [B021](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b021) |
| `route GET "/desk/{ticket}" login shared => work` | Nobody remembers if every colleague was meant to see this | Everybody who is signed in sees every ticket, and the route has to say `shared` | [B035](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b035) |

## Try to break it

Open a ticket with a script and a piece of SQL in it:

```console
$ curl -s -o /dev/null -w "%{redirect_url}\n" -H "Origin: http://localhost:8082" \
    --data-urlencode "name=Eve" --data-urlencode "subject=<script>steal()</script>" \
    --data-urlencode "text='); DROP TABLE tickets; --" http://localhost:8082/tickets
http://localhost:8082/tickets/256d6ba5-92d5-4394-847f-b7f4176502cf

$ curl -s http://localhost:8082/tickets/256d6ba5-92d5-4394-847f-b7f4176502cf | grep -o "<h1>.*</h1>"
<h1>&lt;script&gt;steal()&lt;/script&gt;</h1>
```

<img src="../screenshots/helpdesk-attack.png" alt="The ticket in the browser: the script and the SQL are plain text" width="100%" />

Guess the ticket of somebody else, or come with a host name that is not ours:

```console
$ curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8082/tickets/00000000-0000-4000-8000-000000000000
404
$ curl -s -H "Host: evil.example" http://localhost:8082/
421 Misdirected Request
```

On Windows, type `curl.exe` instead of `curl`, or use Git Bash.

Now be the careless programmer. In line 29 of `src/main.doom`, write `password.hash("hunter2hunter2hunter2")`:

```console
$ doom build
src/main.doom:6: error[B013]: 'secrets' is declared and never used; remove it from 'needs'
src/main.doom:29: error[B033]: this password is written in the source, and everyone who has the program can read it; read it with secret("NAME")
build refused: no artifact was produced
```

Or number the tickets, with `id INTEGER PRIMARY KEY` in line 25:

```console
$ doom build
src/main.doom:25: error[B042]: the column 'id' numbers the records, so anyone can guess the others; make it 'TEXT PRIMARY KEY' or 'TEXT', and fill it with id.new()
build refused: no artifact was produced
```

`python ../attack.py` tries 7 attacks on the running app, and 3 mistakes in its source.

## Run it

```sh
doom build
export DOOM_SECRET_STAFF_PASSWORD="at least fifteen letters"      # in PowerShell: $env:DOOM_SECRET_STAFF_PASSWORD = "at least fifteen letters"
doom run helpdesk.doomed --db helpdesk.db
```

Open <http://localhost:8082/> for a ticket, and <http://localhost:8082/desk> as `staff` with that password. Without a password it does not start:

```console
$ doom run helpdesk.doomed --db helpdesk.db
DOOMED[R050]: secret is not provisioned (execution stopped, fail-closed)
```

<img src="../screenshots/helpdesk-desk.png" alt="The list of all tickets, as the staff sees it" width="100%" />

Test it with `doom test src/main_test.doom`.

## Its Doomfile

```toml
[grants]
db = true
"http.serve" = ["8082"]
secrets = ["STAFF_PASSWORD"]
log = true
```

| | |
| --- | --- |
| `db = true` | its own database, the file after `--db` |
| `"http.serve" = ["8082"]` | one port, on this computer only unless you say otherwise |
| `secrets = ["STAFF_PASSWORD"]` | one secret, from `DOOM_SECRET_STAFF_PASSWORD`. It is in no file |
| `log = true` | lines such as "a new ticket" |
| `[dependencies.kit]` | the look of the pages, pinned by its hash, and with no rights at all |

No files, no other servers, no programs. The app could not send a ticket anywhere, even if somebody wanted it to.

[All five apps](../README.md) · [Doom](https://github.com/AnahatM/doom) · [Every error code](https://github.com/AnahatM/doom/blob/main/docs/errors.md)
