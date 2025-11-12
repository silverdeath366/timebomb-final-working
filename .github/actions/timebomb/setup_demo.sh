#!/bin/bash
# Quick demo setup script for Timebomb

set -e

echo "🧨 Timebomb Demo Setup Script"
echo "==============================="
echo ""

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "❌ GitHub CLI (gh) not found!"
    echo "Install it: https://cli.github.com/"
    exit 1
fi

echo "✅ GitHub CLI found"
echo ""

# Get demo repo name
read -p "Enter demo repository name (e.g., timebomb-demo): " REPO_NAME
REPO_NAME=${REPO_NAME:-timebomb-demo}

echo ""
echo "📦 Creating demo repository: $REPO_NAME"
echo ""

# Create temp directory
TEMP_DIR=$(mktemp -d)
cd "$TEMP_DIR"

echo "1️⃣ Initializing demo repository..."
git init

# Copy Timebomb files
echo "2️⃣ Copying Timebomb files..."
TIMEBOMB_PATH="/home/silver/timebomb"

mkdir -p .github/actions/timebomb
mkdir -p .github/workflows
mkdir -p infrastructure

# Copy action files
cp -r "$TIMEBOMB_PATH"/* .github/actions/timebomb/
rm -rf .github/actions/timebomb/venv  # Don't copy venv

# Copy workflows
cp "$TIMEBOMB_PATH/workflows/timebomb_main.yml" .github/workflows/
cp "$TIMEBOMB_PATH/workflows/timebomb_rollback.yml" .github/workflows/

# Create sample infrastructure
cat > infrastructure/main.tf << 'EOF'
# Sample Terraform configuration for Timebomb demo

terraform {
  required_version = ">= 1.0"
}

# Sample EC2 instance
resource "aws_instance" "web" {
  ami           = "ami-12345678"
  instance_type = "t2.micro"
  
  tags = {
    Name = "demo-web-server"
  }
}

# Sample S3 bucket
resource "aws_s3_bucket" "data" {
  bucket = "demo-data-bucket-12345"
  
  tags = {
    Name = "demo-data"
  }
}
EOF

# Create README
cat > README.md << 'EOF'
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
EOF

echo "3️⃣ Creating initial commit..."
git add .
git commit -m "Initial commit: Timebomb demo setup"

echo "4️⃣ Creating GitHub repository..."
gh repo create "$REPO_NAME" --public --source=. --push

echo ""
echo "✅ Repository created successfully!"
echo ""
echo "5️⃣ Creating test PR..."

# Create test branch
git checkout -b test-timebomb

# Modify infrastructure
cat >> infrastructure/main.tf << 'EOF'

# Adding a new database (this will trigger Timebomb!)
resource "aws_db_instance" "demo" {
  identifier     = "demo-db"
  engine         = "postgres"
  engine_version = "15.3"
  instance_class = "db.t3.micro"
  
  tags = {
    Name = "demo-database"
  }
}
EOF

git add infrastructure/main.tf
git commit -m "test: Add database resource (trigger Timebomb)"
git push origin test-timebomb

# Create PR
PR_URL=$(gh pr create \
  --title "🧪 Test: Add Database Infrastructure" \
  --body "This PR adds a new database resource.

**Expected Behavior:**
- Timebomb should automatically analyze this PR
- You should see a comment appear within 60 seconds
- The comment will include:
  - Risk assessment
  - Affected resources (aws_db_instance.demo)
  - Rollback plan with terraform destroy commands
  - Rollback Now button

**To Test:**
1. Wait for Timebomb comment to appear
2. Review the risk assessment
3. Check the rollback script
4. Try clicking 'Rollback Now' in dry-run mode" \
  --web)

echo ""
echo "==============================="
echo "🎉 DEMO SETUP COMPLETE!"
echo "==============================="
echo ""
echo "📍 Repository: https://github.com/$(gh repo view --json nameWithOwner -q .nameWithOwner)"
echo "📍 Test PR: $PR_URL"
echo ""
echo "⏱️  What happens next:"
echo "   1. GitHub Actions will start running (30-60 seconds)"
echo "   2. Timebomb will analyze the infrastructure changes"
echo "   3. A comment will appear on the PR with:"
echo "      - Risk assessment"
echo "      - Rollback plan"
echo "      - Rollback Now button"
echo ""
echo "👀 Watch it happen:"
echo "   - Go to the PR: $PR_URL"
echo "   - Check the Actions tab for logs"
echo "   - Wait for Timebomb's comment!"
echo ""
echo "🎯 This is what Timebomb does automatically on EVERY PR!"
echo ""

# Cleanup
cd - > /dev/null
rm -rf "$TEMP_DIR"

