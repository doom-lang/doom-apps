# Ledger

<p>
  <a href="https://github.com/doom-lang/doom"><img src="https://raw.githubusercontent.com/doom-lang/doom/main/docs/assets/judged.svg" alt="Judged by Doom" height="20" /></a>
  <img src="https://img.shields.io/badge/may_touch-one_database,_one_folder,_port_8081-b4ff00?style=flat-square&labelColor=04140b" alt="May touch one database, one folder and port 8081" />
</p>

**Invoices for many people on one server.** Open an account, add customers, write invoices with lines and tax, and see who still owes
you. Everybody sees only their own books, because the program does not compile otherwise.

<img src="../screenshots/ledger-invoice.png" alt="An invoice on a sheet of paper, with three lines, tax and the amount to pay" width="100%" />

## How it works

<img src="../art/ledger.svg" alt="How a request to add a line travels through Ledger, and the seven places where Doom steps in" width="100%" />

## Where Doom steps in

| The line in the source | In another language | In Doom | Rule |
| --- | --- | --- | --- |
| `login "/login" accounts second_factor => frame` | Weeks of work: sessions, resets, codes, and one mistake in them is enough | Names, passwords, codes from an app, recovery codes and sessions are part of the language | [B034](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b034) |
| `route GET "/invoices/{invoice}" login live => show_invoice` | One forgotten check, and the page is open to everybody | A route has to say who may use it | [B001](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b001) |
| `WHERE id = {id} AND owner = {owner} AND paid IS NULL` | Without the owner, Bob changes the address and adds a line to the invoice of Ann | Without the owner there is no program | [B035](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b035) |
| `VALUES ({id}, {owner}, {name}, {email})` | Text glued into SQL, and `'); DROP TABLE customers; --` is a customer | It looks glued, and is bound as a value | [B020](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b020) |
| `invoices (id TEXT PRIMARY KEY` | Invoice 17 tells everybody that there are 16 more | The key is a random `Id`. A numbered one does not compile | [B042](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b042) |
| `route POST "/invoices/{invoice}/paid" login live => mark_paid` | As a GET, a picture on another site marks your invoices as paid | A GET that changes something does not compile, and a POST of another site gets a 403 | [B012](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b012) |
| `keeps cents >= 0 && cents <= 1000000` | A negative price turns an invoice into a refund | There is no such line, not in the program and not in a row of the database | [R043](https://github.com/doom-lang/doom/blob/main/docs/errors.md#r043) |
| `route POST "/leave" login fresh "5m" => leave` | Somebody finds your laptop open, and your books are gone | For what cannot be undone, Doom asks for the password again | [fresh](https://github.com/doom-lang/doom/blob/main/docs/accounts.md#the-words) |

## Try to break it

Start it, and ask for an invoice without an account:

```console
$ curl -s -o /dev/null -w "%{http_code} %{redirect_url}\n" http://localhost:8081/invoices/1
303 http://localhost:8081/login?next=%2Finvoices%2F1
```

Send a form in the name of another web site:

```console
$ curl -s -H "Origin: https://evil.example" -d "name=x" http://localhost:8081/customers
403 Forbidden
```

On Windows, type `curl.exe` instead of `curl`, or use Git Bash.

Now be the careless programmer. Delete ` AND owner = {owner}` in line 105 of `src/books.doom`:

```console
$ doom build
src/books.doom:105: error[B035]: this query uses the request but not who is signed in, so a changed request could reach the data of someone else; use the second parameter of the handler in the query, or write 'shared' in the route if everyone who is signed in may do this
build refused: no artifact was produced
```

Or write `count: 0` in line 245 of `src/main.doom`:

```console
$ doom build
src/main.doom:245: error[B043]: this value never keeps the promise of its struct, 'count >= 1 && count <= 10000'
build refused: no artifact was produced
```

Or open the program that was already built, `ledger.doomed`, in an editor and change one word:

```console
$ doom run ledger.doomed
judgment failed[J002]: seal mismatch: the artifact was modified after it was built
```

`python ../attack.py` tries 17 attacks on the running app, and 9 mistakes in its source.

## Money

Amounts are whole cents, and [`src/money.doom`](src/money.doom) says what must never happen to them:

```rust
pub struct Line { what: Str, count: Int, cents: Int }
    keeps count >= 1 && count <= 10000
    keeps cents >= 0 && cents <= 1000000

pub struct Bill { net: Int, tax: Int, gross: Int }
    keeps net >= 0 && tax >= 0 && gross == net + tax
```

`doom prove` shows what cannot fail, whoever types what. In this module that is everything. A price from a form or from the database
cannot be known before, so the machine looks at each of them when it comes:

```console
$ doom prove
...
src/money.doom:56: proved   ensures   result.gross >= net && result.gross <= 2 * net
src/money.doom:59: proved   keeps     net >= 0 && tax >= 0 && gross == net + tax
src/money.doom:59: proved   overflow  net + tax
...
```

<img src="../screenshots/ledger-report.png" alt="The report: a column for what was paid in each month, and a bar for each customer" width="100%" />

The charts are text and boxes, without a script. Below each is a table with the same numbers, for a screen reader and for you.

## Run it

```sh
doom build
doom run ledger.doomed --db ledger.db
```

Open <http://localhost:8081/>, open an account, add a customer and write an invoice. A click on your name leads to the second factor:
scan the picture with the app on your phone, and from then on a stolen password is not enough.

A changed page takes the place of the old one without loading everything again. Without JavaScript it works as well. Print an invoice,
and only the sheet comes out. It fits a phone, too:

<p>
  <img src="../screenshots/ledger-phone.png" alt="The same invoice on a phone" width="300" />
  <img src="../screenshots/ledger-codes.png" alt="The page that shows a picture to scan with an app for codes" width="520" />
</p>

If the port is taken, [choose another one](../README.md#if-a-port-is-taken).

Test it with `doom test`.

## What is where

| | |
| --- | --- |
| [`src/main.doom`](src/main.doom) | the routes, the forms and the pages |
| [`src/books.doom`](src/books.doom) | everything that asks or changes the database. Each query names the owner |
| [`src/money.doom`](src/money.doom) | the calculation, with its contracts |
| [`src/look.doom`](src/look.doom) | colours, type and the sheet of paper |

## Its Doomfile

```toml
[grants]
db = true
"http.serve" = ["8081"]
"fs.read" = ["exports/"]
"fs.write" = ["exports/"]

# Money is only ever calculated.
[grants.module.money]
db = false
```

| | |
| --- | --- |
| `db = true` | its own database, the file after `--db` |
| `"http.serve" = ["8081"]` | one port, on this computer only unless you say otherwise |
| `"fs.read"`, `"fs.write"` | one folder, for the table that your tax adviser gets |
| `[grants.module.money]` | the module that calculates gets less than the app: not even the database |
| `[dependencies.ui]` | the [library for pages](https://github.com/doom-lang/doom/blob/main/docs/ui.md) that comes with Doom, pinned by its hash, and with no rights at all |

No other servers, no programs, no secrets.

[All five apps](../README.md) · [Doom](https://github.com/doom-lang/doom) · [Every error code](https://github.com/doom-lang/doom/blob/main/docs/errors.md)
