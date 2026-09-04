# leetcode-checker

Checks whether a list of LeetCode usernames have solved a list of LeetCode
problems, and logs the results to the console.

## Usage

1. Edit `usernames.txt` — one LeetCode username per line.
2. Edit `problems.txt` — one problem per line, using the slug from the
   problem's URL (e.g. `https://leetcode.com/problems/two-sum/` -> `two-sum`).
3. Run:

   ```
   python leetcode_checker.py
   ```

4. For each user, it prints a summary line. If they've solved every
   problem, that's the whole line. Otherwise, each missing problem is
   listed underneath:

   ```
   lee215 2/2 all leetcode good
   votrubac 1/2
    - Missing two-sum
   ```

Optional flags:

```
python leetcode_checker.py -u usernames.txt -p problems.txt --delay 1.0
```

- `-u` / `--usernames-file`
- `-p` / `--problems-file`

- `--delay` controls the pause (in seconds) between requests to LeetCode.
  Keep this reasonable to avoid getting rate-limited.

No dependencies to install — the script only uses the Python standard
library.

## How it works

The script queries LeetCode's public GraphQL endpoint
(`https://leetcode.com/graphql`), the same one leetcode.com's own frontend
uses.

## Important limitation

LeetCode does not provide a public API for a user's full solve history.
The only per-user data available without that user's own login session is
their **last 20 accepted submissions across all problems** (not just the
ones you're checking).

This means:

- If a user solved a target problem **recently** (within their last 20
  accepted submissions), it will correctly count as solved.
- If a user solved a target problem a while ago and has since solved 20+
  *other* problems, it will show up as missing even though they did solve
  it — this is a false negative, not a bug.

This tool is best suited for checking recently-assigned problems (e.g.
homework due this week), not a user's entire lifetime history. There is no
public workaround for this — the restriction is enforced by LeetCode's
server, not by how the data is fetched.

Other possible output lines:

- `USERNAME USER NOT FOUND` — the username doesn't exist on LeetCode.
- `USERNAME ERROR: ...` — a network or API error occurred for that user.
