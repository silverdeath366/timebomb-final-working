# 🚀 Timebomb Setup Guide

This guide will help you integrate Timebomb into your repository step by step.

## Prerequisites

- GitHub repository with infrastructure code (Terraform, Helm, or Kubernetes)
- GitHub Actions enabled
- OpenAI API key (optional, but recommended for AI risk analysis)

## Step-by-Step Setup

### Step 1: Copy Timebomb to Your Repository

#### Option A: As a Submodule (Recommended)

```bash
cd your-repository
git submodule add https://github.com/timebomb/timebomb.git .github/actions/timebomb
git commit -m "Add Timebomb action"
```

#### Option B: Copy Files Directly

```bash
cd your-repository
mkdir -p .github/actions/timebomb
git clone https://github.com/timebomb/timebomb.git /tmp/timebomb
cp -r /tmp/timebomb/* .github/actions/timebomb/
rm -rf /tmp/timebomb
git add .github/actions/timebomb
git commit -m "Add Timebomb action"
```

### Step 2: Create Workflow Files

Create `.github/workflows/timebomb.yml`:

```yaml
name: Timebomb Rollback Analysis

on:
  pull_request:
    types: [opened, synchronize, reopened]
    paths:
      - '**.tf'
      - '**.tfvars'
      - '**/Chart.yaml'
      - '**/values.yaml'
      - '**.yaml'
      - '**.yml'

permissions:
  contents: read
  pull-requests: write

jobs:
  timebomb-analysis:
    name: Generate Rollback Plan
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout
        uses: actions/checkout@v4
        with:
          fetch-depth: 0
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install Timebomb
        run: |
          pip install -r .github/actions/timebomb/requirements.txt
      
      - name: Run Timebomb
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
          PR_NUMBER: ${{ github.event.pull_request.number }}
          REPOSITORY: ${{ github.repository }}
        run: |
          cd .github/actions/timebomb
          python main.py
```

Create `.github/workflows/timebomb-rollback.yml`:

```bash
cp .github/actions/timebomb/workflows/timebomb_rollback.yml .github/workflows/
```

### Step 3: Configure Secrets

1. Go to your repository on GitHub
2. Navigate to `Settings` → `Secrets and variables` → `Actions`
3. Add secrets:

#### Required:
- `GITHUB_TOKEN` - Automatically provided (no action needed)

#### Optional but Recommended:
- `OPENAI_API_KEY` - Your OpenAI API key
  - Get one at: https://platform.openai.com/api-keys
  - Without this, Timebomb uses heuristic-based risk analysis

### Step 4: Test the Setup

Create a test PR with infrastructure changes:

```bash
# Create a test branch
git checkout -b test-timebomb

# Make a small infrastructure change
echo '# Test change' >> your-terraform-file.tf

# Commit and push
git add .
git commit -m "Test: Trigger Timebomb"
git push origin test-timebomb

# Create PR via GitHub CLI or web interface
gh pr create --title "Test Timebomb" --body "Testing rollback plan generation"
```

Wait a few moments, and Timebomb should:
1. Detect the infrastructure change
2. Analyze the risk
3. Generate a rollback plan
4. Post a comment on your PR

### Step 5: Verify Installation

Check the following:

- [ ] Workflow appears in `.github/workflows/`
- [ ] PR comment appears with rollback plan
- [ ] Risk badge is displayed
- [ ] Rollback scripts are generated
- [ ] "Rollback Now" link is present

## Customization

### Disable Specific Infrastructure Types

Edit your workflow file:

```yaml
- name: Run Timebomb
  env:
    TERRAFORM_ENABLED: 'true'   # Set to 'false' to disable
    HELM_ENABLED: 'true'         # Set to 'false' to disable
    K8S_ENABLED: 'true'          # Set to 'false' to disable
```

### Adjust Trigger Paths

Modify the `paths:` section to match your repository structure:

```yaml
on:
  pull_request:
    types: [opened, synchronize, reopened]
    paths:
      - 'infrastructure/**/*.tf'      # Only terraform in infra folder
      - 'helm-charts/**'              # Only helm charts
      - 'k8s/production/**/*.yaml'    # Only production K8s manifests
```

### Add Required Tools

If you need Terraform, Helm, or kubectl available:

```yaml
steps:
  - name: Setup Terraform
    uses: hashicorp/setup-terraform@v3
    with:
      terraform_version: 1.6.0
  
  - name: Setup Helm
    uses: azure/setup-helm@v3
    with:
      version: 'v3.13.0'
  
  - name: Setup kubectl
    uses: azure/setup-kubectl@v3
    with:
      version: 'v1.28.0'
```

## Troubleshooting

### Timebomb doesn't run on my PR

**Possible causes:**
1. PR doesn't modify infrastructure files
   - Solution: Check `paths:` filter in workflow
2. Workflow file not in correct location
   - Solution: Must be in `.github/workflows/`
3. GitHub Actions disabled
   - Solution: Enable in repo settings

### No comment appears on PR

**Possible causes:**
1. Insufficient permissions
   - Solution: Ensure `pull-requests: write` permission
2. GITHUB_TOKEN not configured
   - Solution: Add `GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}`
3. Workflow failed
   - Solution: Check Actions tab for error logs

### AI risk analysis not working

**Possible causes:**
1. OPENAI_API_KEY not set
   - Solution: Add secret in repository settings
2. API quota exceeded
   - Solution: Check OpenAI usage dashboard
3. API key invalid
   - Solution: Generate new key at platform.openai.com

### Rollback workflow doesn't appear

**Possible causes:**
1. Workflow file not copied correctly
   - Solution: Ensure `timebomb_rollback.yml` is in `.github/workflows/`
2. Permissions insufficient
   - Solution: Check workflow has required permissions

## Advanced Configuration

### Custom Python Path

If you have custom Python requirements:

```yaml
- name: Setup Python Environment
  run: |
    pip install -r requirements.txt
    pip install -r .github/actions/timebomb/requirements.txt
```

### Integration with Existing Workflows

Add Timebomb to existing workflow:

```yaml
jobs:
  existing-job:
    # ... your existing steps ...
  
  timebomb:
    needs: existing-job
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      # ... Timebomb steps ...
```

### Notifications

Add Slack notification after Timebomb runs:

```yaml
- name: Notify Slack
  if: always()
  uses: slackapi/slack-github-action@v1
  with:
    payload: |
      {
        "text": "Timebomb analysis complete for PR #${{ github.event.pull_request.number }}"
      }
  env:
    SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK_URL }}
```

## Next Steps

1. ✅ Complete setup following this guide
2. ✅ Test with a sample PR
3. ✅ Review generated rollback plans
4. ✅ Customize for your infrastructure
5. ✅ Train team on using rollback feature
6. ✅ Document your rollback procedures

## Support

If you encounter issues:

1. Check the [Troubleshooting](#troubleshooting) section above
2. Review [GitHub Actions logs](../../actions)
3. Open an issue: https://github.com/timebomb/timebomb/issues
4. Join discussions: https://github.com/timebomb/timebomb/discussions

---

**Need help?** Open an issue with:
- Your workflow file content
- Action logs from GitHub Actions tab
- Description of expected vs actual behavior

