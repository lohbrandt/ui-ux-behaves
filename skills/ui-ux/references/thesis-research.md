# Findings from university theses

Theses are where much careful interface research first appears, often years before it reaches a
textbook. The findings below were found by the thesis scout (`tools/thesis-scout/` in the
repository: open archives, a local model, every quote checked word for word against the abstract)
and then read and decided by a person. Each row says what the thesis found, what the suite takes
from it, and which rule it shaped.

Each finding rests on one study. The suite takes it as a safe default the person can switch, not
as a law; where a later study disagrees, the row is revised.

| Thesis | Finding | What the suite takes from it | Rule |
|---|---|---|---|
| Khuc (2024), [Investigating the effects of different feedback combinations on perceived online wait time](https://doi.org/10.17918/00010606), Drexel University | Survey study with 134 participants comparing 7 combinations of 4 progress indicators: "Looped Animation + Skeleton Screen" was most effective in shortening perceived wait time; combinations with a skeleton generally felt faster, combinations with a percent-done animation offered more clarity and transparency. | A loading page shows its skeleton at once, with calm motion inside it (still with "reduce motion"); longer, measurable work shows percent done or steps. A spinner over the page stays out: it hides the page instead of showing what is coming. | `page.loading` |
| Masarakal (2010), [Improving expertise-sensitive help systems](http://hdl.handle.net/10388/etd-03152010-120307), University of Saskatchewan | In four experiments, people responded to help interruptions differently depending on their expertise with the task; they valued them when their expertise was low. A help system that detected task expertise (classifier accuracy 90 %) and matched how strongly a hint draws attention to it (overt for novices, subtle for average and poor users, none for experts) was effective and valued. | Hints follow the person's own experience with the task: clear the first times, then quieter, none unprompted for those who do it regularly; always reachable on request; the person can choose "Always", "As needed" or "Never". Experience is counted from use, never assumed from a role. | `page.hint`, `hint.collect` |
| Aghaei (2013), [Adaptive affective computing: Countering user frustration](http://hdl.handle.net/10012/7386), University of Waterloo | Two-group experiment: after induced delays, one group saw a "please wait" pop-up, the other additionally a visual transition to an interface with calming colours and larger touch targets. Recovery from frustration (skin conductance) took significantly longer with the adaptive interface in the first trial; the author names the large colour difference, the link between the change and the frustrating moment, and a transition that was not subtle enough as possible causes. | A screen that rebuilds itself at a bad moment makes things worse, even when the change is meant to help. Adaptive changes are offered, not imposed, come at a calm point and gently, keep place and input, and can be switched back in one step. | `change.familiar`, `touch.target` |
