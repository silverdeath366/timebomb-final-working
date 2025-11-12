# 🧨 Timebomb - Infrastructure Rollback Planner

[![GitHub Actions](https://img.shields.io/badge/GitHub-Actions-2088FF?logo=github-actions&logoColor=white)](https://github.com/features/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Timebomb** is a GitHub Action that automatically generates real-time rollback plans for pull requests involving infrastructure changes. It analyzes Terraform, Helm, and Kubernetes manifest changes, assesses risk using AI, and provides one-click rollback capabilities.

## 🚀 Features

- **🔍 Automatic Detection** - Identifies infrastructure changes in PRs (Terraform, Helm, K8s)
- **🤖 AI-Powered Risk Analysis** - Uses OpenAI to assess blast radius and provide recommendations
- **📋 Rollback Plan Generation** - Creates executable rollback scripts automatically
- **💬 PR Integration** - Posts detailed rollback plans as PR comments
- **🔴 One-Click Rollback** - Emergency rollback with workflow dispatch
- **✅ Safety First** - Dry-run mode, confirmation required, comprehensive validation

## 📸 Example Output

When Timebomb analyzes your PR, it posts a comment like this:

```markdown
# 🧨 Timebomb Rollback Plan Generated

Hey @username! I've analyzed your infrastructure changes and prepared a rollback plan.

## Risk Assessment

![Risk: Medium](https://img.shields.io/badge/Risk-Medium-yellow)

**Summary:** Database configuration changes with potential impact on backend services

**Affected Components:**
- Terraform infrastructure
- PostgreSQL RDS
- Redis Cache

## 📋 Recommendations

- Backup database before applying changes
- Test in staging environment first
- Plan deployment during maintenance window
- Monitor query performance closely
- Have database administrator on standby

---

## 🔄 Rollback Plans

<details>
<summary><b>🏗️ Terraform Rollback</b></summary>

### Terraform Rollback Plan

**Files Changed:** 3
- infra/rds.tf
- infra/redis.tf
- infra/vpc.tf

**Resources to Destroy:** 2
- aws_db_instance.postgres
- aws_elasticache_cluster.redis

```bash
#!/bin/bash
# Timebomb Terraform Rollback Script
set -euo pipefail

echo '🧨 Starting Terraform rollback...'
terraform init -input=false
terraform destroy -target=aws_db_instance.postgres -auto-approve
terraform destroy -target=aws_elasticache_cluster.redis -auto-approve
echo '✅ Rollback completed'
```

</details>

---

## 🚨 Emergency Rollback

If you need to rollback these changes immediately:

[🔴 Rollback Now](https://github.com/owner/repo/actions/workflows/timebomb_rollback.yml)

> ⚠️ **Warning:** Review the rollback plan carefully before executing.
```

## 🛠️ Installation

### 1. Add to Your Repository

Create `.github/workflows/timebomb.yml`:

```yaml
name: Timebomb Rollback Analysis

on:
  pull_request:
    types: [opened, synchronize, reopened]

permissions:
  contents: read
  pull-requests: write

jobs:
  timebomb:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Run Timebomb
        uses: timebomb/timebomb@v1
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          openai_api_key: ${{ secrets.OPENAI_API_KEY }}
          pr_number: ${{ github.event.pull_request.number }}
          repository: ${{ github.repository }}
```

### 2. Configure Secrets

Add these secrets to your repository (`Settings` → `Secrets and variables` → `Actions`):

- `GITHUB_TOKEN` - Automatically provided by GitHub Actions
- `OPENAI_API_KEY` - Your OpenAI API key for AI risk analysis

### 3. Copy Workflow Files

Copy these files to your repository:

```bash
mkdir -p .github/workflows
cp workflows/timebomb_main.yml .github/workflows/
cp workflows/timebomb_rollback.yml .github/workflows/
```

### 4. Install as Standalone Action (Alternative)

You can also use Timebomb directly in your repository:

```bash
# Clone the repository
git clone https://github.com/timebomb/timebomb.git .github/actions/timebomb

# Install dependencies
cd .github/actions/timebomb
pip install -r requirements.txt
```

## 📚 Usage

### Automatic Analysis

Timebomb automatically runs when:
- A PR is opened
- New commits are pushed to an existing PR
- A PR is reopened

It only activates if infrastructure files are changed:
- `*.tf`, `*.tfvars` (Terraform)
- `Chart.yaml`, `values.yaml`, `templates/*.yaml` (Helm)
- `*.yaml`, `*.yml` (Kubernetes manifests)

### Manual Rollback

#### Via GitHub UI

1. Go to `Actions` → `Timebomb - Execute Rollback`
2. Click `Run workflow`
3. Enter:
   - **PR Number:** The PR to rollback
   - **Rollback Type:** `terraform`, `helm`, `kubernetes`, or `all`
   - **Dry Run:** Check to preview without making changes
   - **Confirmation:** Type `ROLLBACK` to confirm (required for actual rollback)

#### Via GitHub CLI

```bash
# Dry run
gh workflow run timebomb_rollback.yml \
  -f pr_number=123 \
  -f rollback_type=all \
  -f dry_run=true

# Actual rollback (requires confirmation)
gh workflow run timebomb_rollback.yml \
  -f pr_number=123 \
  -f rollback_type=terraform \
  -f dry_run=false \
  -f confirm_rollback=ROLLBACK
```

## ⚙️ Configuration

### Input Parameters

| Parameter | Description | Required | Default |
|-----------|-------------|----------|---------|
| `github_token` | GitHub API token | Yes | - |
| `openai_api_key` | OpenAI API key | No | - |
| `pr_number` | Pull request number | Yes | - |
| `repository` | Repository name (owner/repo) | Yes | - |
| `terraform_enabled` | Enable Terraform analysis | No | `true` |
| `helm_enabled` | Enable Helm analysis | No | `true` |
| `k8s_enabled` | Enable Kubernetes analysis | No | `true` |

### Environment Variables

You can also configure via environment variables:

```yaml
env:
  GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  PR_NUMBER: ${{ github.event.pull_request.number }}
  REPOSITORY: ${{ github.repository }}
  TERRAFORM_ENABLED: 'true'
  HELM_ENABLED: 'true'
  K8S_ENABLED: 'true'
```

## 🧠 AI Risk Analysis

Timebomb uses OpenAI GPT-4 to analyze infrastructure changes and provide:

### Risk Levels

- **🟢 Low** - Minor changes, low impact
- **🟡 Medium** - Moderate changes, some risk
- **🟠 High** - Significant changes, high risk
- **🔴 Critical** - Major changes, critical risk

### Analysis Output

The AI provides:
1. **Natural language summary** of changes
2. **Affected components** list
3. **Blast radius** assessment
4. **Specific recommendations** for safe deployment

### Example AI Analysis

```
RISK_LEVEL: HIGH

SUMMARY: Database schema changes affecting production RDS instance with 
potential downtime. Changes include column type modifications and index 
additions that require table locks.

AFFECTED_COMPONENTS: 
- AWS RDS PostgreSQL (production-db)
- Backend API services
- Database connection pool

BLAST_RADIUS: 
High - Affects all backend services, potential 5-10 minute downtime during 
migration, impacts all users during deployment window.

RECOMMENDATIONS:
- Schedule during maintenance window (low traffic period)
- Notify all users in advance
- Create full database backup before migration
- Test migration on staging with production-like data volume
- Have DBA on standby during deployment
- Monitor query performance for 24h after deployment
- Prepare quick rollback procedure
```

### Fallback Mode

If OpenAI API is not available or configured, Timebomb uses heuristic-based analysis:
- File count-based risk assessment
- Standard infrastructure recommendations
- Comprehensive rollback plans still generated

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install -r requirements.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=rollback_generator --cov-report=html

# Run specific test file
pytest tests/test_diff_parser.py -v

# Run tests matching pattern
pytest -k "test_terraform" -v
```

### Test Structure

```
tests/
├── test_diff_parser.py       # Diff parsing and file detection
├── test_risk_analyzer.py     # AI risk analysis and fallback
└── test_rollback_generation.py  # Rollback plan generation
```

## 🏗️ Architecture

### Project Structure

```
timebomb/
├── action.yml                 # GitHub Action metadata
├── main.py                    # Entry point and orchestration
├── rollback_generator/        # Core modules
│   ├── __init__.py
│   ├── diff_parser.py        # Parse PR diffs
│   ├── terraform_rollback.py # Terraform rollback logic
│   ├── helm_rollback.py      # Helm rollback logic
│   ├── risk_analyzer.py      # AI-powered risk analysis
│   └── github_client.py      # GitHub API interactions
├── workflows/                 # GitHub Actions workflows
│   ├── timebomb_main.yml     # Main analysis workflow
│   └── timebomb_rollback.yml # Rollback execution workflow
├── tests/                     # Test suite
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

### Workflow

```
┌─────────────────┐
│   PR Created    │
│   or Updated    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Timebomb Main  │
│    Workflow     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Detect Infra   │
│    Changes      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Parse Diffs   │
│  Identify Types │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  AI Risk        │
│  Analysis       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Generate       │
│  Rollback Plans │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Post Comment   │
│  to PR          │
└─────────────────┘
```

## 🔒 Security

### Best Practices

1. **Secrets Management**
   - Never commit API keys or tokens
   - Use GitHub Secrets for sensitive data
   - Rotate tokens regularly

2. **Permissions**
   - Minimal required: `contents: read`, `pull-requests: write`
   - Never use `contents: write` unless necessary
   - Review workflow permissions regularly

3. **Rollback Safety**
   - Dry-run mode enabled by default
   - Confirmation required for actual rollbacks
   - All commands logged for audit trail
   - Rollback scripts reviewed before execution

4. **Code Review**
   - Review all rollback plans before execution
   - Test in staging environment first
   - Require approval for high-risk changes

### Threat Model

- **Malicious PR changes**: Timebomb only analyzes, doesn't auto-execute
- **Compromised credentials**: Use short-lived tokens, rotate regularly
- **Accidental rollbacks**: Confirmation required, dry-run default
- **Supply chain**: Pin dependencies, verify checksums

## 🚦 Limitations

- **Terraform State**: Requires access to remote state for full analysis
- **Helm History**: Needs access to Helm release history in cluster
- **K8s Manifests**: Cannot detect out-of-band kubectl changes
- **AI Analysis**: Requires OpenAI API key (fallback available)
- **Large PRs**: May truncate diffs >8000 chars for AI analysis

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure all tests pass: `pytest`
5. Format code: `black . && flake8`
6. Submit a pull request

### Development Setup

```bash
# Clone repository
git clone https://github.com/timebomb/timebomb.git
cd timebomb

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest

# Format code
black .
flake8
```

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- HashiCorp for Terraform
- Helm community
- Kubernetes project
- GitHub Actions team

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/timebomb/timebomb/issues)
- **Discussions**: [GitHub Discussions](https://github.com/timebomb/timebomb/discussions)
- **Documentation**: [Wiki](https://github.com/timebomb/timebomb/wiki)

## 🗺️ Roadmap

- [ ] Support for AWS CloudFormation
- [ ] Support for Ansible playbooks
- [ ] Slack/Discord notifications
- [ ] Rollback plan validation before PR merge
- [ ] Cost impact analysis
- [ ] Multi-cloud support (Azure, GCP)
- [ ] Integration with incident management tools
- [ ] Historical rollback analytics

---

<div align="center">

**Built with ❤️ for DevOps Engineers**

[⭐ Star on GitHub](https://github.com/timebomb/timebomb) | [📖 Documentation](https://github.com/timebomb/timebomb/wiki) | [🐛 Report Bug](https://github.com/timebomb/timebomb/issues)

</div>

