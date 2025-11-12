# Timebomb Demo Repository

This repository demonstrates the Timebomb GitHub Action.

## What is Timebomb?

Timebomb automatically:
- Detects infrastructure changes in PRs
- Analyzes risk using AI
- Generates rollback plans
- Posts detailed comments on PRs

## Try it!

1. Create a PR that modifies `infrastructure/main.tf`
2. Watch Timebomb automatically analyze it
3. See the rollback plan in the PR comment
4. Try the "Rollback Now" button (in dry-run mode)

## Files

- `infrastructure/main.tf` - Sample Terraform configuration
- `.github/workflows/timebomb_main.yml` - Main workflow
- `.github/workflows/timebomb_rollback.yml` - Rollback workflow

## Additional Documentation

This is just a documentation update - no infrastructure changes.

Timebomb should NOT trigger or show LOW risk.
