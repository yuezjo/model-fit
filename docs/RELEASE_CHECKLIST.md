# Release checklist

1. Confirm the intended version, one public entry and matching English and Chinese manuals.
2. Run [the checks](TESTING.md). Document what actually ran. Exercise migration in an isolated target including a failed activation.
3. Exclude private data, paths, credentials and backups. Retain license and attribution. Check that the candidate has no installation side effects on import.
4. Only with separate release authorization, select the verified commit, package it, and create a fresh tag. Preserve existing tags and releases unless explicitly directed.
5. Verify the complete archive and the lightweight archive containing only the complete skill folder and license. Compare runtime bytes and test from extraction.
6. Review both manuals and pre-release notes. If authorized, publish the approved pre-release and verify visibility, tag commit, both downloads and actual CI status.
