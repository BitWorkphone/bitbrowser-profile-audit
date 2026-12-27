# Naming browser profiles: a short guide

A name has one job. It lets a person who didn't create the profile pick the right one, in two seconds, on a small screen. Everything below follows from that.

## Three patterns that work

### 1. Prefix and client

```text
CL-bakery
CL-garage
CL-optician
```

Good for agencies and bookkeepers. The prefix groups client profiles together when the list is sorted, and separates them from tests and internal work. Use the name the team says aloud. If everybody calls the client "the garage," don't write `CL-mueller-automotive-gmbh`.

### 2. Prefix, project and market

```text
SHOP-lamps-fr
SHOP-lamps-de
QA-checkout-de
```

Good for companies with one shop in several countries, and for testing your own site by language. Put the country code last, always, in two letters. When someone filters for `-de`, they get exactly the German ones.

### 3. Number, role and place

```text
01-desk
02-support-berlin
03-support-lyon
```

Good for teams that hand a profile from one shift to the next. The number sets the order of the morning round. Leave a gap when a location closes, and don't reuse its number.

Pick one. Mixing two patterns is worse than having none, because people stop trusting the list.

## What doesn't belong in a name

1. **Passwords, phone numbers and email addresses.** Names show up in window titles, screenshots and screen sharing.
2. **Dates.** `CL-bakery-2026` raises the question of what happens in January.
3. **Your name.** Profiles outlive responsibilities. The owner goes into the note.
4. **"New", "final", "test2".** Everyone knows how that ends.

## The note: four lines

```text
Owner: Mia
Purpose: shop admin and supplier mail for the bakery
Access agreed: yes, invitation from 12 Jan 2027
Review: 1 April 2027
```

The third line is the one that saves you. It says that the client invited you with a proper role, and since when. If you can't fill it in, that's a conversation to have with the client before you open the profile again.

The review date keeps the list short. A profile whose date has passed gets a new date or gets deleted. There's no third option.

## Cleaning up an existing list

Forty profiles, six naming styles, half the notes empty. It's a normal starting point.

1. Run the audit and save the result: `python profile_audit.py --format csv > report.csv`
2. Start with **duplicates**. Open both, find the one with the current sign-ins, move the notes, and delete the other one a week later rather than today.
3. Then **secrets in notes**. Move them to a password manager and change them, since you don't know who has read the note.
4. Then **empty names**. If nobody can say what a profile is for, stop using it for two weeks. Usually nobody asks.
5. **Pattern** last. Renaming is quick once you know which profiles stay.

Rename in the client by hand, ten at a time. A bulk rename through the API is possible, and this project leaves it out on purpose: the renaming is where you notice that two "different" clients are the same company.

## The Friday routine

Ten minutes, one person, every week:

1. ☐ Run the audit. Zero findings, or a list with names next to it.
2. ☐ Compare profiles with current contracts. A profile without a contract gets a question.
3. ☐ Look at who has access. People who left shouldn't be there on Monday.
4. ☐ Move expired review dates forward, or delete the profile.
5. ☐ Write one line in the team chat: "38 profiles, 0 findings, 1 deleted."

That last line looks like bureaucracy. In practice it's the reason the routine survives the second month.

![A tidy desk with a card index box holding colored profile cards in order, a clipboard with ticks and a plant](../assets/profile-naming-card-index.jpg)

## Running it on a schedule

On Linux and macOS, a cron line is enough. `run-audit.sh` stands for a two-line wrapper of your own that fetches the token and starts the script:

```bash
0 9 * * 5  cd ~/tools/bitbrowser-profile-audit && ./run-audit.sh
```

On Windows, use Task Scheduler. In both cases BitBrowser has to be running, since the Local API belongs to the client. Read the token from your system's credential store inside the wrapper script. A token written into a scheduled command is visible to anyone who can open the task.

## Names and assistants

If you use an AI assistant through BitBrowser's MCP server, give it rules that match your names:

```text
List the profiles whose names start with CL-.
Open only the profile I name, and only if exactly one name matches.
If two match, show both and stop.
Don't create, edit or delete profiles. Don't click or type in web pages.
```

"Exactly one" is the important part. With clean names it costs nothing. With two bakeries, it prevents the mistake this whole page is about.

## Questions

**How long should a name be?** Under 32 characters. Open a few windows side by side and see where the title gets cut.

**Upper case or lower case?** Upper case for the prefix, lower case for the rest. It's readable, and typos stand out.

**What about non-Latin names?** Change the pattern. `'^[A-Z]{2,5}-[\w-]+$'` accepts letters from most scripts.

**We have two brands with the same product. Which goes first?** The one you'd search for. If the support team thinks in brands, the brand comes first.

**Do groups replace prefixes?** Groups are useful inside the client. A prefix also survives in exports, notes and screenshots. Use both if you like, and let them agree.

**Can the free plan be audited too?** The script doesn't care. BitBrowser's free plan has 10 browser profiles, a list small enough to get right on the first afternoon.
