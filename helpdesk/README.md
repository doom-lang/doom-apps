# Helpdesk

<p>
  <a href="https://github.com/doom-lang/doom"><img src="https://raw.githubusercontent.com/doom-lang/doom/main/docs/assets/judged.svg" alt="Judged by Doom" height="20" /></a>
  <img src="https://img.shields.io/badge/may_touch-one_database,_one_folder,_port_8082,_one_mail_server,_a_model_on_this_computer-b4ff00?style=flat-square&labelColor=04140b" alt="May touch one database, one folder, port 8082, one mail server and a model on this computer" />
</p>

**Anybody opens a ticket, without an account, and gets a private link to it.** The staff sees all tickets behind a log-in and answers, and
the answer appears on the page of the visitor. The link is the key: it holds a random Id, so there is nothing to count through.

<img src="../screenshots/helpdesk-ticket.png" alt="A ticket with a question and a picture of Tom, and the answer of the helpdesk" width="100%" />

## How it works

<img src="../art/helpdesk.svg" alt="How a ticket travels through Helpdesk, and the eight places where Doom steps in" width="100%" />

## Where Doom steps in

| The line in the source | In another language | In Doom | Rule |
| --- | --- | --- | --- |
| `if !account.invite(address) { return false }` | Everybody shares one password, or anybody can join | Only somebody on the desk invites. The link in the mail works once, and a visitor cannot make the app write to an address of their choice | [B031](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b031) |
| `let id = id.new()` | Ticket 41 is yours, so ticket 40 is worth a look | 122 random bits. Numbered tickets do not compile | [B042](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b042) |
| `let id = id.parse(id) else { return none }` | Whatever stands in the address goes to the database | What is no `Id` never gets there | [B040](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b040) |
| `VALUES ({id}, {ticket}, {by}, {text}, {now}, {picture})` | `'); DROP TABLE tickets; --` | It looks glued, and is bound as a value | [B020](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b020) |
| `let kind = upload.kind(photo)` | A page with a script comes in as `cat.png` and is served as a page | The first bytes say what a file is, and it gets a name of its own | [R021](https://github.com/doom-lang/doom/blob/main/docs/errors.md#r021) |
| `let body = ui.typed(m.text)` | The staff opens a ticket, and the script of a stranger runs in their browser | Escaped, and no page runs a script but the one of Doom | [B021](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b021) |
| `route GET "/desk/{ticket}" login shared live "10s" => work` | Nobody remembers if every colleague was meant to see this | Everybody who is signed in sees every ticket, and the route has to say `shared` | [B035](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b035) |
| `personal.share(text.join(lines, "\n\n"))` | What customers wrote ends up at an AI company, and nobody noticed when it began | A text about a person goes to a model only where the source says so | [B045](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b045) |

## Try to break it

Open a ticket with a script and a piece of SQL in it:

```console
$ curl -s -o /dev/null -w "%{redirect_url}\n" -H "Origin: http://localhost:8082" \
    --form-string "name=Eve" --form-string "subject=<script>steal()</script>" \
    --form-string "text='); DROP TABLE tickets; --" http://localhost:8082/tickets
http://localhost:8082/tickets/9a929580-c6f9-4e21-9044-5983f8be382c

$ curl -s http://localhost:8082/tickets/9a929580-c6f9-4e21-9044-5983f8be382c | grep -o "<h1>.*</h1>"
<h1>&lt;script&gt;steal()&lt;/script&gt;</h1>
```

<img src="../screenshots/helpdesk-attack.png" alt="The ticket in the browser: the script and the SQL are plain text" width="100%" />

Send a page that calls itself a picture to your ticket:

```console
$ echo '<script>steal()</script>' > cat.png
$ curl -s -H "Origin: http://localhost:8082" -F "text=Look" -F "photo=@cat.png" \
    http://localhost:8082/tickets/9a929580-c6f9-4e21-9044-5983f8be382c | grep -o "This is no [^<]*"
This is no PNG, JPEG or WebP.
```

Guess the ticket of somebody else, or come with a host name that is not ours:

```console
$ curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8082/tickets/00000000-0000-4000-8000-000000000000
404
$ curl -s -H "Host: evil.example" http://localhost:8082/
421 Misdirected Request
```

On Windows, type `curl.exe` instead of `curl`, or use Git Bash.

Now be the careless programmer. Ask the model without `personal.share(...)` in line 18 of `src/suggest.doom`:

```console
$ doom build
src/suggest.doom:18: error[B045]: this is about somebody who is signed in, and it goes to an AI model that others run; if they may read it, say so with personal.share(text), or ask without it
build refused: no artifact was produced
```

Or number the tickets, with `tickets (id INTEGER PRIMARY KEY` in line 31 of `src/main.doom`:

```console
$ doom build
src/main.doom:31: error[B042]: the column 'id' numbers the records, so anyone can guess the others; make it 'TEXT PRIMARY KEY' or 'TEXT', and fill it with id.new()
build refused: no artifact was produced
```

`python ../attack.py` tries 14 attacks on the running app, and 2 mistakes in its source.

## Run it

```sh
doom build
mkdir mail
doom run helpdesk.doomed --db helpdesk.db --mail-folder mail --input owner=ann@example.com
```

The first person on the desk is `owner`, and there is no password to begin with. The invitation is a file in `mail/` here, because of
`--mail-folder`. Open the link in it, choose a password, and invite the others at <http://localhost:8082/people>. Tickets come from
<http://localhost:8082/>.

<img src="../screenshots/helpdesk-desk.png" alt="The list of all tickets, as the staff sees it" width="100%" />

<p>
  <img src="../screenshots/helpdesk-new.png" alt="The page where a visitor opens a ticket" width="620" />
  <img src="../screenshots/helpdesk-phone.png" alt="A ticket on a phone" width="205" />
</p>

Without `--mail-folder`, mails go to the server that stands in the source and in the `Doomfile`: put yours there, instead of
`smtp.example.com`, and your address after `login`. [Accounts and mail](https://github.com/doom-lang/doom/blob/main/docs/accounts.md) explains it.

If the port is taken, [choose another one](../README.md#if-a-port-is-taken).

Test it with `doom test`.

## A model that helps

Start it with `--input model=NAME`, and a ticket has a button *Suggest an answer*. It asks a model on this computer, at the port
11434, where Ollama and others listen. The suggestion lands in the form, below a note that a model wrote it. Somebody reads it, changes it
and sends it, or does not: the program has no way to send it by itself.

Without `--input model` there is no such button, and nothing is asked. A ticket can talk a model into nonsense. It cannot get further than
that, because what a model says is text from outside, like the ticket.

## What is where

| | |
| --- | --- |
| [`src/main.doom`](src/main.doom) | the routes, the forms and the pages |
| [`src/tickets.doom`](src/tickets.doom) | everything that asks or changes the database, and the pictures |
| [`src/suggest.doom`](src/suggest.doom) | the question to the model |
| [`src/look.doom`](src/look.doom) | colours, type and bubbles |

## Its Doomfile

```toml
[grants]
db = true
"http.serve" = ["8082"]
"fs.read" = ["pictures/"]
"fs.write" = ["pictures/"]
mail = ["smtp.example.com"]
net = ["http://127.0.0.1:11434"]
log = true
```

| | |
| --- | --- |
| `db = true` | its own database, the file after `--db` |
| `"http.serve" = ["8082"]` | one port, on this computer only unless you say otherwise |
| `"fs.read"`, `"fs.write"` | one folder, for the pictures of visitors |
| `mail = ["smtp.example.com"]` | one mail server, for invitations and for the note in the morning |
| `net = ["http://127.0.0.1:11434"]` | a model on this computer, and only the module `suggest` may ask it |
| `log = true` | lines such as "a new ticket" |
| `[dependencies.chat]` | puts questions to a model into words. It cannot send them |
| `[dependencies.ui]` | the [library for pages](https://github.com/doom-lang/doom/blob/main/docs/ui.md) that comes with Doom, pinned by its hash, and with no rights at all |

No programs, no secrets, and no server of anybody else.

[All five apps](../README.md) · [Doom](https://github.com/doom-lang/doom) · [Every error code](https://github.com/doom-lang/doom/blob/main/docs/errors.md)
