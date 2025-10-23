#!/bin/bash

echo "📁 Final repository structure:"
tree -a -I '.git|__pycache__|*.pyc'

echo ""
echo "📊 Git status:"
git status

echo ""
echo "🔍 Recent commits:"
git log --oneline -10 --graph --decorate

echo ""
echo "🌐 Remote repository:"
git remote -v