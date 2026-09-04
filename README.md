# leetcode-checker

Checks whether a list of LeetCode usernames have solved a list of LeetCode
problems, and writes the results to a CSV.

## Usage

1. Edit `usernames.txt` — one LeetCode username per line.
2. Edit `problems.txt` — one problem per line, using the slug from the
   problem's URL (e.g. `https://leetcode.com/problems/two-sum/` -> `two-sum`).
3. Run:

   ```
   python leetcode_checker.py
   ```

4. Results are written to `results.csv` — one row per username. If a user
   has solved every problem, the row shows `x/x` (e.g. `3/3`). If any are
   missing, it lists which ones, e.g. `Missing: two-sum, valid-parentheses`.

Optional flags:

```
python leetcode_checker.py --usernames-file usernames.txt --problems-file problems.txt --output results.csv --delay 1.0
```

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
  accepted submissions), it will correctly show as `Solved`.
- If a user solved a target problem a while ago and has since solved 20+
  *other* problems, it will show as `Not found in recent AC` even though
  they did solve it — this is a false negative, not a bug.

This tool is best suited for checking recently-assigned problems (e.g.
homework due this week), not a user's entire lifetime history. There is no
public workaround for this — the restriction is enforced by LeetCode's
server, not by how the data is fetched.

Other possible cell values:

- `USER NOT FOUND` — the username doesn't exist on LeetCode.
- `ERROR: ...` — a network or API error occurred for that user.
