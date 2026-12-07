# Repair Pr 2263 Conflict Rebase Ec2 Q 250

<!-- drafted by the CIOS dev queue (job #3808, model tier large); merged on green CI, reported -->
## Design for PR 2263 Repair via Rebase

The repair targets conflict resolution on branch ec2/q-2508-implement-gui-terminal-slice-b-keyboard- by rebasing onto main. The approach isolates the terminal slice changes in gui.c and related input paths, then removes any grafted sections that exceed minimal scope. Rebase proceeds only after confirming clean state on the target, with de-graft applied where file sizes or dependency counts appear inflated beyond kernel baseline. Final landing occurs solely when CI reports green across all required checks. This sequence preserves additive history, avoids direct overwrites, and limits surface area to the keyboard integration slice. Mid-path verification on remote ensures no local shortcuts bypass the guard conditions. The resulting merge maintains freestanding C11 constraints and existing driver interfaces without introducing new symbols or altering boot paths.
