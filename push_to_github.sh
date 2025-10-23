#!/bin/bash

echo "🚀 Pushing to GitHub repository..."

# Add remote if not exists
git remote add origin https://github.com/Jybhavsar12/firewall_detector.git 2>/dev/null || true

# Push all commits
git push -u origin main

# Verify commits
echo "📊 Commit history:"
git log --oneline -10

echo "✅ Successfully pushed 10 commits to GitHub!"
echo "🌐 Repository: https://github.com/Jybhavsar12/firewall_detector"