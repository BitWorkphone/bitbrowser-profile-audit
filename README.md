# bitbrowser-profile-audit

A read-only Python check for the names and notes of your browser profiles.

![A dark terminal window next to a stack of browser profile cards, two of them outlined in amber, with a green shield](assets/bitbrowser-profile-audit-cover.jpg)

Two people create a profile for the same client on the same morning. One calls it `CL-bakery`, the other `cl-bakery`. Both sign in to the shop admin, and from then on every task has a fifty-fifty chance of landing in the profile with the outdated notes. Nothing breaks. It only gets a little slower every week.

This script finds that kind of thing in [BitBrowser](https://www.bitbrowser.net/). It reads the profile list through the Local API on your own computer and reports six problems: empty names, names outside your pattern, names that are too long, duplicates, missing notes, and notes that seem to contain a password.

> I do content work with BitBrowser. This is an independent project, not an official BitBrowser repository, and nobody at BitBrowser reviews it.

## What it does and what it never does

| Does | Never does |
|---|---|
| Calls one endpoint, `POST /browser/list` | Opens, closes, creates, edits or deletes a profile |
| Keeps five fields: id, number, name, note, group | Stores or prints cookies, proxies or fingerprints |
| Sends your token to `127.0.0.1` only | Accepts a remote address, even by mistake |
| Prints text, CSV or JSON | Sends anything to a server |

No dependencies. One file, under 200 lines, Python 3.11 or newer. Read it before you run it. That's a good habit with any script that asks for a token.

## Quick start

1. In the BitBrowser client, open Settings, Browser Settings, Local API. Turn on authentication and copy the token. Check the port shown there, the default is 54345.
2. Put the token in an environment variable, so it doesn't end up in your shell history or in a file:

```bash
# macOS and Linux
read -s BITBROWSER_TOKEN && export BITBROWSER_TOKEN
```

```powershell
# Windows PowerShell
$env:BITBROWSER_TOKEN = Read-Host "Token"
```

3. Run it:

```bash
python profile_audit.py
```

No BitBrowser at hand? The example file shows the output without any connection:

```text
$ python profile_audit.py --from-file examples/profiles.json
#1     CL-bakery                    duplicate-name  2 profiles share this name
#2     cl-bakery                    duplicate-name  2 profiles share this name
#3                                  empty-name      give the profile a name
#2     cl-bakery                    empty-note      add owner and purpose
#2     cl-bakery                    name-pattern    does not match ^[A-Z]{2,5}-[a-z0-9-]+$
#5     CL-garage                    secret-in-note  move credentials to a password manager
5 profiles checked, 6 findings
```

The exit code is 0 when everything is fine and 1 when there are findings, which is all a scheduled job needs to know.

## Options

| Option | Meaning |
|---|---|
| `--rules rules.toml` | Your own naming pattern and limits |
| `--from-file list.json` | Audit a saved list instead of the API |
| `--format text`, `csv` or `json` | Output format |
| `--url` | Local address, if your port isn't 54345 |

## Your own rules

Copy `examples/rules.toml` and edit it:

```toml
name_pattern = '^(CL|QA|DEV)-[a-z0-9-]+$'
require_note = true
max_name_length = 32
secret_words = ["password", "passwd", "pwd", "2fa", "secret", "token"]
```

A misspelled rule stops the script with a message. I prefer that to a rule that is silently ignored for half a year.

Not sure which pattern to choose? [docs/naming-guide.md](docs/naming-guide.md) compares three, with the reasons for each and a Friday routine.

## Rules in detail

**empty-name.** The profile shows up as a number. Numbers are fine for a computer and useless for the person who covers your holiday.

**name-pattern.** The name doesn't match your regular expression. The default wants a short upper-case prefix, a dash, then lower-case words.

**long-name.** Long names get cut off in the window title, and the part that differs is usually at the end.

**duplicate-name.** Compared without regard to upper and lower case, because that's how people read.

**empty-note.** A note answers two questions: whose is it, and what is it for?

**secret-in-note.** Looks for words such as "password" in the note. It can't see whether a real password follows, so treat it as a reason to look. The note itself is never printed.

## Tests

```bash
pip install pytest
python -m pytest
```

The tests start a small fake API on a random local port. They check paging beyond 100 profiles, that only `/browser/list` is called, that extra fields such as proxy credentials are dropped, and that a non-local address is refused.

One limit you should know about: BitBrowser's API page describes the request for `/browser/list` but not the full response. The script therefore accepts a plain list as well as an object with a `list` field. If your version answers differently, open an issue with the field names and leave out the values.

## Using it next to an AI assistant

BitBrowser 7.1.5 and later include an MCP server, so an assistant can list and open profiles by name. Clean names matter more there than anywhere else, since "open the bakery profile" has to mean one profile. Run the audit first, then connect the assistant.

![A monitor with a table of colored blocks, two rows outlined in amber, next to a terminal window](assets/profile-audit-findings.jpg)

## Where it fits

The script covers browser profiles only. BitBrowser's other products are BitCloudPhone for Android, BitCloudPhone-iOS, BitCloudPC, CloudPC Connector, the Synchronizer and LunaWork. Cloud phones have their own list in the API and would need their own rules. If you'd use that, say so in an issue.

If you're still choosing a browser and want to see alternatives first, I keep a [comparison of five antidetect browsers](https://gotoproxy.com/best-anti-detect-browsers-in-2026/) on GoToProxy, which is my own site.

## Contributing

Bug reports are welcome, and so are rules that helped your team. Please remove client names, tokens and addresses from anything you paste. Pull requests should keep the script read-only and free of dependencies.

## License

MIT, see [LICENSE](LICENSE).
