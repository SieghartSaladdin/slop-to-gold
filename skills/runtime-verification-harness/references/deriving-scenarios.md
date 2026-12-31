# Deriving Scenarios for Any Kind of App

Do not pick scenarios from a list for "web" or "game". Derive them from what the feature
touches. The same questions work for a website, a game, a chat agent, a CLI, a mobile app,
or firmware.

## Ask What the Feature Touches

| The feature touches | Ask | Scenario kind |
| :--- | :--- | :--- |
| Input from a user or another system | What if it is empty, malformed, huge, or sent twice? | `edge` |
| Something outside its control (network, model, disk, device, another process) | What if it is slow, refuses, or stops halfway? | `failure` |
| State that outlives one action | What if the user leaves, reloads, restarts, or repeats it many times? | `edge` |
| Things that happen at the same time | What if they overlap or arrive in the wrong order? | `edge` |
| A resource with a limit (time, memory, frames, tokens, money, battery) | What is the worst realistic amount, and which number must it stay under? | `load` |
| Permission or private data | What if the wrong person tries it? | `failure` |

Skip rows the feature does not touch. Every feature still needs at least one `happy`, one
`edge`, and one `failure` scenario. If nothing external can fail, use an action the feature
must refuse as the `failure` scenario.

## Example: One Question, Three Projects

"What if something outside its control stops halfway?"

- Chat agent: the model stream drops mid-reply. The partial reply stays and a retry appears.
- Game: the save file is cut short by a crash. The game loads the previous save and says so.
- CLI: the disk fills during export. The command exits non-zero and leaves no half-written file.

## Real or Simulated

Run `happy` and `load` scenarios against the real dependency, once, so the proof is not
about a fake. Simulate `failure` scenarios. Say in the report which ones were simulated.

## Budgets Need a Number From This Project

Screenshots cannot show dropped frames, leaked memory, or wasted tokens. Give every `load`
scenario a `budget` with a `metric` and a `min` or `max`. Take the limit from the project's
own target (its frame rate, its cost per request). With no target, measure before the change
and require that it does not get worse. For something entirely new, propose a number. Tell
the user which one it was, and if the starting number was already poor.

Measure under the conditions the user will have. A headless run, a virtual display, or a
debug build can report numbers that mean nothing for the real app; if that is all you have,
say so next to the number.

For anything that may leak, measure the same thing after the first and the last of many
repeats, and budget the growth.
