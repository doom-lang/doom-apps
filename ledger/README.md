# Ledger

<p>
  <a href="https://github.com/AnahatM/doom"><img src="https://raw.githubusercontent.com/AnahatM/doom/main/docs/assets/judged.svg" alt="Judged by Doom" height="20" /></a>
  <img src="https://img.shields.io/badge/may_touch-one_database,_port_8081-b4ff00?style=flat-square&labelColor=04140b" alt="May touch one database and port 8081" />
</p>

**Invoices for many people on one server.** Open an account, add customers, write invoices with lines and tax, and see who still owes
you. Everybody sees only their own books, because the program does not compile otherwise.

<img src="../screenshots/ledger-invoice.png" alt="An invoice with three lines, tax and the amount to pay" width="100%" />

## How it works

<img src="../art/ledger.svg" alt="How a request to add a line travels through Ledger, and the seven places where Doom steps in" width="100%" />

## Where Doom steps in

| The line in the source | In another language | In Doom | Rule |
| --- | --- | --- | --- |
| `route GET "/invoices/{invoice}" login => show_invoice` | One forgotten check, and the page is open to everybody | A route has to say who may use it. The runtime makes the form, the session and the cookie | [B001](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b001) |
| `WHERE i.id = {id} AND i.owner = {user}` | Without the owner, Bob changes the address and reads the invoice of Ann | Without the owner there is no program | [B035](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b035) |
| `WHERE name = {name}` | Text glued into SQL, and `' OR '1'='1` signs in as anybody | It looks glued, and is bound as a value | [B020](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b020) |
| `invoices (id TEXT PRIMARY KEY` | Invoice 17 tells everybody that there are 16 more | The key is a random `Id`. A numbered one does not compile | [B042](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b042) |
| `let hash = password.hash(` | A fast hash, or none. A stolen table is a list of passwords | Argon2id. A fast hash and a plain password do not compile | [B034](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b034) |
| `route POST "/invoices/{invoice}/paid" login => mark_paid` | As a GET, a picture on another site marks your invoices as paid | A GET that changes something does not compile, and a POST of another site gets a 403 | [B012](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b012) |
| `rows = html("{rows}<tr><td>{what}</td>` | A customer named `<script>` runs in your browser | Escaped, and scripts are off for every page | [B021](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b021) |
| `requires cents >= 0 && cents <= 1000000` | A negative price turns an invoice into a refund | The function does not begin | [R042](https://github.com/AnahatM/doom/blob/main/docs/errors.md#r042) |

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

Now be the careless programmer. Delete ` AND owner = {user}` in line 210 of `src/main.doom`:

```console
$ doom build
src/main.doom:210: error[B035]: this query uses the request but not who is signed in, so a changed request could reach the data of someone else; use the second parameter of the handler in the query, or write 'shared' in the route if everyone who is signed in may do this
build refused: no artifact was produced
```

Or open the program that was already built, `ledger.doomed`, in an editor and change one word:

```console
$ doom run ledger.doomed
judgment failed[J002]: seal mismatch: the artifact was modified after it was built
```

`python ../attack.py` tries 11 attacks on the running app, and 8 mistakes in its source.

## Money

Amounts are whole cents, and [`src/money.doom`](src/money.doom) says what must never happen to them:

```rust
pub fn gross(net: Int, percent: Int) -> Int
    requires net >= 0 && net <= 1000000000000
    requires percent >= 0 && percent <= 100
    ensures result >= net
{
    return net + tax(net, percent)
}
```

`doom prove` shows what cannot fail, whoever types what. The machine checks the rest for every call:

```console
$ doom prove
...
src/money.doom:30: checked  requires  net >= 0 && net <= 1000000000000
src/money.doom:31: checked  requires  percent >= 0 && percent <= 100
src/money.doom:32: proved   ensures   result >= net
src/money.doom:34: proved   overflow  net + tax(net, percent)
...
51 proved, 14 checked at run time
```

## Run it

```sh
doom build
doom run ledger.doomed --db ledger.db
```

Open <http://localhost:8081/>, open an account, add a customer and write an invoice. Print one, and it comes out on white paper without the forms. It fits a phone as well:

<img src="../screenshots/ledger-phone.png" alt="The same invoice on a phone" width="300" />

Test it with `doom test src/main_test.doom` and `doom test src/money_test.doom`.

## Its Doomfile

```toml
[grants]
db = true
"http.serve" = ["8081"]

# Money is only ever calculated.
[grants.module.money]
db = false
```

| | |
| --- | --- |
| `db = true` | its own database, the file after `--db` |
| `"http.serve" = ["8081"]` | one port, on this computer only unless you say otherwise |
| `[grants.module.money]` | the module that calculates gets less than the app: not even the database |
| `[dependencies.kit]` | the look of the pages, pinned by its hash, and with no rights at all |

No files, no other servers, no programs, no secrets.

[All five apps](../README.md) · [Doom](https://github.com/AnahatM/doom) · [Every error code](https://github.com/AnahatM/doom/blob/main/docs/errors.md)
