# Local installation and recovery

Copy the complete `model-fit` folder to `~/.agents/skills/` or a repository's `.agents/skills/`. Keep the agent metadata, scripts, references and assets together. For the full package, prefer the included Python 3.9+ installer for updates.

## Preview before applying

From the extracted project, run `python3 install.py`. To inspect a different scan directory, add `--target <directory>` to both preview and application. The installer operates only on that target.

- **INSTALL** creates the single entry.
- **KEEP** leaves a matching current folder unchanged.
- **UPDATE** backs up a matching entry and replaces its release files. Extra local files remain in the new folder.
- **ARCHIVE** moves each recognized Goldilocks or Cheapskate entry, including staged entries and personal additions, intact into the backup area. Old customizations stay in that backup for manual review.

Run `python3 install.py --apply` to apply the plan. Reload the client if needed. The optional installer uses only the standard library. It never runs discovery, edits the host configuration, opens the private calibration file or changes other skill roots.

Backups use `<target-parent>/model-fit-backups/<timestamp-id>/` outside the scan directory. The installer validates names, rejects symlinks and Git checkouts, stages a replacement and rolls back ordinary write failures. Avoid concurrent edits. An interrupted machine may require manual restoration. Preserve the printed backup directory if rollback fails.

## Restore

Stop using the affected entries. Move the new `model-fit/` folder to a safe location outside the scan directory. Copy the desired backed-up folders into their original locations. Leave unrelated skills untouched. Reload the client and confirm the expected entries. Private calibration is stored separately.

If installing manually, back up the active and earlier folders outside the scan root first. Avoid duplicate copies in overlapping roots. Symlinked installations need manual management.
