# 🤖 Automated PR Review System

## Quick Start

This repository now includes an **automated PR review system** that helps maintainers efficiently review pull requests by automatically checking code quality, compliance, and best practices.

### What It Does

✅ **Automatic Code Quality Checks**
- Runs pylint on all changed Python files
- Validates code style and formatting
- Checks indentation compliance

✅ **Avocado Framework Compliance**
- Ensures proper Test class structure
- Validates required imports and methods
- Checks test naming conventions

✅ **Documentation & Licensing**
- Verifies GPL license headers
- Checks for author information
- Ensures docstrings are present

✅ **PowerPC & OS Compatibility**
- Identifies PowerPC-specific code
- Validates RHEL and SUSE compatibility
- Checks architecture handling

✅ **Smart Reviewer Assignment**
- Detects code owners from git history
- Suggests appropriate reviewers
- Auto-assigns domain experts

✅ **Test Log Requirements**
- Requests test execution logs
- Requires logs from RHEL and SUSE
- Validates test results

✅ **Commit Message Validation**
- Checks commit message format
- Ensures Signed-off-by is present
- Validates message structure

## For Contributors

### Before Submitting a PR

1. **Run local checks:**
   ```bash
   pip install -r requirements-travis.txt
   inspekt checkall --disable-lint W,R,C,E1002,E1101,E1103,E1120,F0401,I0011,E0203,E711,W605,E721 --no-license-check
   inspekt indent
   inspekt style
   ```

2. **Follow the PR template** - It will guide you through required information

3. **Provide test logs** - Execute tests on RHEL and SUSE PowerPC systems

4. **Use proper commit format:**
   ```
   Short description (max 72 chars)
   
   Detailed explanation of changes.
   
   Signed-off-by: Your Name <your.email@example.com>
   ```

### What to Expect

When you submit a PR, the automated review will:
1. Run within 2-5 minutes
2. Post a comprehensive review comment
3. Highlight any issues found
4. Suggest appropriate reviewers
5. Request test logs if not provided

### Review Status Indicators

- ❌ **Changes Required** - Critical issues must be fixed
- ⚠️ **Review Recommended** - Warnings should be addressed
- ✅ **Looks Good** - No critical issues found

## For Maintainers

### Quick Setup

1. **Enable GitHub Actions permissions:**
   - Settings → Actions → General
   - Select "Read and write permissions"
   - Enable "Allow GitHub Actions to create and approve pull requests"

2. **That's it!** The system is ready to use.

### Review Workflow

1. Automated review runs on new PRs
2. Check the review comment for issues
3. Verify test logs are provided
4. Perform manual review as needed
5. Approve and merge when ready

## Documentation

- 📖 **[Complete Guide](docs/AUTOMATED_REVIEW_GUIDE.md)** - Detailed documentation
- 🔧 **[Setup Instructions](docs/SETUP_INSTRUCTIONS.md)** - Installation and configuration
- 📝 **[PR Template](.github/PULL_REQUEST_TEMPLATE.md)** - Contributor guide

## Configuration Files

```
.github/
├── workflows/
│   └── pr_review_automation.yml       # GitHub Actions workflow
├── scripts/
│   ├── automated_reviewer.py          # Main review script
│   ├── review_config.json             # Configuration
│   └── requirements.txt               # Dependencies
└── PULL_REQUEST_TEMPLATE.md           # PR template
```

## Example Review Output

```markdown
# 🤖 Automated PR Review Summary

**PR #123**: Add new disk test for NVMe devices
**Author**: @contributor
**Files Changed**: 3

## ❌ Critical Issues
- Missing 'from avocado import Test' import in io/disk/nvme_test.py
- Commit abc1234: Missing 'Signed-off-by:'

## ⚠️ Warnings
- Consider adding author information in io/disk/nvme_test.py
- Test class should have docstring

## 💡 Suggestions
- io/disk/nvme_test.py: Ensure test handles both RHEL and SUSE distributions

## 👥 Suggested Reviewers
**io/disk/nvme_test.py**:
- maintainer@example.com
- contributor@example.com

## 📋 Test Execution Required
Please provide test logs for:
- RHEL on PowerPC
- SUSE on PowerPC

## 📊 Review Status
**Status**: ❌ Changes Required
Please address the critical issues before merging.
```

## Benefits

### For Contributors
- ⚡ **Faster feedback** - Get immediate code review
- 📚 **Learn best practices** - Understand coding standards
- 🎯 **Clear guidance** - Know exactly what to fix

### For Maintainers
- ⏱️ **Save time** - Automated initial review
- 🎯 **Focus on logic** - Less time on style issues
- 👥 **Better assignment** - Auto-suggest reviewers
- 📊 **Consistent standards** - Enforce guidelines automatically

## Customization

Edit `.github/scripts/review_config.json` to customize:
- Review rules and requirements
- Test platform requirements
- Notification settings
- Code quality thresholds

## Support

- **Issues**: Open an issue in this repository
- **IRC**: #avocadoTest on irc.oftc.net
- **Documentation**: See `docs/` directory

## Contributing to the Review System

Improvements to the automated review system are welcome! Please:
1. Test changes thoroughly
2. Update documentation
3. Follow the same review standards

---

**Status**: ✅ Active and Ready
**Version**: 1.0
**Last Updated**: 2026-02-26