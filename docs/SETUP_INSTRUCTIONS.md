# Automated PR Review System - Setup Instructions

## Prerequisites

- GitHub repository with Actions enabled
- Admin access to the repository
- Python 3.8 or higher

## Installation Steps

### 1. Repository Setup

The automated review system files are already in place:
```
.github/
├── workflows/
│   └── pr_review_automation.yml       # GitHub Actions workflow
├── scripts/
│   ├── automated_reviewer.py          # Main review script
│   ├── review_config.json             # Configuration file
│   └── requirements.txt               # Python dependencies
└── PULL_REQUEST_TEMPLATE.md           # PR template for contributors
```

### 2. GitHub Secrets Configuration

No additional secrets are required! The workflow uses the built-in `GITHUB_TOKEN` which is automatically provided by GitHub Actions.

### 3. GitHub Actions Permissions

Ensure GitHub Actions has the necessary permissions:

1. Go to repository **Settings** → **Actions** → **General**
2. Under "Workflow permissions", select:
   - ✅ **Read and write permissions**
3. Check:
   - ✅ **Allow GitHub Actions to create and approve pull requests**
4. Click **Save**

### 4. Enable GitHub Actions

1. Go to repository **Actions** tab
2. If Actions are disabled, click **"I understand my workflows, go ahead and enable them"**
3. The workflow will now run automatically on new PRs

### 5. Test the Setup

Create a test PR to verify the system works:

```bash
# Create a test branch
git checkout -b test-automated-review

# Make a small change
echo "# Test" >> test_file.py

# Commit with proper format
git add test_file.py
git commit -s -m "test: Add test file

This is a test commit to verify automated review system.

Signed-off-by: Your Name <your.email@example.com>"

# Push and create PR
git push origin test-automated-review
```

Then create a PR on GitHub and watch the automated review run!

## Configuration

### Customizing Review Rules

Edit `.github/scripts/review_config.json` to customize:

```json
{
  "review_rules": {
    "require_license_header": true,      // Enforce GPL license header
    "require_author_info": true,         // Require author information
    "require_docstrings": true,          // Require class/method docstrings
    "require_test_logs": true,           // Request test execution logs
    "require_signed_off_by": true,       // Enforce Signed-off-by in commits
    "min_commit_message_lines": 3,       // Minimum commit message length
    "max_header_length": 72              // Max commit header length
  },
  "test_requirements": {
    "required_os": ["RHEL", "SUSE"],     // Required test platforms
    "required_arch": ["PowerPC", "ppc64le"]  // Required architectures
  }
}
```

### Customizing Pylint Rules

The system uses the existing pylint configuration from `requirements-travis.txt` and `.travis.yml`.

To modify pylint rules, update the workflow file:
```yaml
- name: Analysing the code with pylint
  run: |
    inspekt checkall --disable-lint W,R,C,E1002,E1101,E1103,E1120,F0401,I0011,E0203,E711,W605,E721 --no-license-check
```

## Workflow Triggers

The automated review runs on:
- **pull_request** events:
  - `opened` - When a new PR is created
  - `synchronize` - When new commits are pushed to PR
  - `reopened` - When a closed PR is reopened

To add more triggers, edit `.github/workflows/pr_review_automation.yml`:
```yaml
on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]
```

## Monitoring

### View Workflow Runs

1. Go to repository **Actions** tab
2. Click on **"Automated PR Review"** workflow
3. View individual runs and logs

### Check Review Comments

1. Open any PR
2. Look for comment from **github-actions[bot]**
3. Review summary will be posted automatically

### Download Artifacts

Review artifacts are saved for each run:
- `lint_results.txt` - Pylint output
- `review_summary.md` - Full review summary
- `code_owners.json` - Detected code owners

To download:
1. Go to workflow run
2. Scroll to **Artifacts** section
3. Download **review-results**

## Troubleshooting

### Issue: Workflow not running

**Check:**
- GitHub Actions are enabled
- Workflow file syntax is correct
- PR targets the `master` branch

**Solution:**
```bash
# Validate workflow syntax
cd .github/workflows
python -m yaml pr_review_automation.yml
```

### Issue: Permission denied errors

**Check:**
- Workflow permissions are set to "Read and write"
- GITHUB_TOKEN has pull-request write access

**Solution:**
1. Settings → Actions → General
2. Set "Read and write permissions"
3. Re-run the workflow

### Issue: Python dependencies not installing

**Check:**
- requirements-travis.txt exists
- Python version is 3.8+

**Solution:**
```yaml
- name: Install dependencies
  run: |
    pip install --upgrade pip
    pip install -r requirements-travis.txt
    pip install -r .github/scripts/requirements.txt
```

### Issue: Review comment not posted

**Check:**
- GITHUB_TOKEN has correct permissions
- PR is not from a fork (forks have limited permissions)

**Solution for forks:**
Add this to workflow:
```yaml
permissions:
  pull-requests: write
  issues: write
```

### Issue: Code owner detection fails

**Check:**
- Git history is fetched (fetch-depth: 0)
- Repository has commit history

**Solution:**
```yaml
- name: Checkout PR code
  uses: actions/checkout@v4
  with:
    fetch-depth: 0  # Fetch full history
```

## Advanced Configuration

### Adding Custom Checks

Edit `.github/scripts/automated_reviewer.py` to add custom checks:

```python
def check_custom_rule(self, file_path: str, content: str) -> List[str]:
    """Add your custom check here"""
    issues = []
    
    # Your custom logic
    if 'some_pattern' in content:
        issues.append(f"Custom issue in {file_path}")
    
    return issues

# Add to analyze_file method
self.review_issues.extend(self.check_custom_rule(file_path, content))
```

### Integrating with External Tools

Add external tool checks to the workflow:

```yaml
- name: Run custom security scan
  run: |
    pip install bandit
    bandit -r . -f json -o security_report.json

- name: Check for secrets
  run: |
    pip install detect-secrets
    detect-secrets scan --baseline .secrets.baseline
```

### Email Notifications

Add email notifications for critical issues:

```yaml
- name: Send notification
  if: steps.review.outputs.has_critical_issues == 'true'
  uses: dawidd6/action-send-mail@v3
  with:
    server_address: smtp.gmail.com
    server_port: 465
    username: ${{ secrets.EMAIL_USERNAME }}
    password: ${{ secrets.EMAIL_PASSWORD }}
    subject: Critical issues in PR #${{ github.event.pull_request.number }}
    body: Check the automated review for details
    to: maintainers@example.com
```

## Maintenance

### Regular Updates

Keep dependencies updated:
```bash
# Update Python packages
pip install --upgrade -r requirements-travis.txt
pip install --upgrade -r .github/scripts/requirements.txt

# Update GitHub Actions
# Edit .github/workflows/pr_review_automation.yml
# Update action versions (e.g., actions/checkout@v4 → actions/checkout@v5)
```

### Monitoring Performance

Track workflow execution time:
1. Go to Actions tab
2. Check average run duration
3. Optimize if runs take > 5 minutes

### Backup Configuration

Regularly backup configuration files:
```bash
# Backup review configuration
cp .github/scripts/review_config.json .github/scripts/review_config.json.backup

# Backup workflow
cp .github/workflows/pr_review_automation.yml .github/workflows/pr_review_automation.yml.backup
```

## Support and Resources

- **Documentation**: See `docs/AUTOMATED_REVIEW_GUIDE.md`
- **GitHub Actions Docs**: https://docs.github.com/en/actions
- **PyGithub Docs**: https://pygithub.readthedocs.io/
- **Avocado Framework**: https://avocado-framework.github.io/

## Next Steps

1. ✅ Verify GitHub Actions permissions
2. ✅ Test with a sample PR
3. ✅ Review and customize configuration
4. ✅ Train team on new workflow
5. ✅ Monitor first few PRs
6. ✅ Gather feedback and iterate

---

**Setup Complete!** The automated PR review system is now ready to help maintain code quality in your repository.