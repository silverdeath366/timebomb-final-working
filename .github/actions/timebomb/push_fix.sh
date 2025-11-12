#!/bin/bash
# Push workflow fix to repository

set -e

echo "🔧 Pushing workflow fix to GitHub..."

cd /home/silver/timebomb

# Copy fixed workflow
cp workflows/timebomb_rollback.yml /tmp/timebomb_rollback_fixed.yml

# Clone the repo
TEMP_DIR=$(mktemp -d)
cd "$TEMP_DIR"

gh repo clone silverdeath366/timebomb-test-2

cd timebomb-test-2

# Update the workflow file
cp /tmp/timebomb_rollback_fixed.yml .github/workflows/timebomb_rollback.yml

# Commit and push
git add .github/workflows/timebomb_rollback.yml
git commit -m "fix: Resolve workflow syntax error in rollback workflow"
git push origin master

echo "✅ Fix pushed successfully!"
echo ""
echo "🎯 Now create the PR:"
echo "   1. Go to: https://github.com/silverdeath366/timebomb-test-2"
echo "   2. Click the green 'Compare & pull request' button"
echo "   3. Click 'Create pull request'"
echo "   4. Wait 60 seconds"
echo "   5. See Timebomb's comment! 🎉"

cd /home/silver/timebomb
rm -rf "$TEMP_DIR"

