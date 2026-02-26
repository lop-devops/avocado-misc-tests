# Automated PR Review System Guide

## Overview

The avocado-misc-tests repository uses an automated PR review system to help maintainers efficiently review pull requests. This system automatically checks code quality, compliance with avocado framework guidelines, and ensures proper testing practices.

## Features

### 1. **Automatic Code Quality Checks**
- Pylint compliance validation
- Code style verification using inspekt
- Indentation and formatting checks

### 2. **Avocado Framework Compliance**
- Validates proper Test class inheritance
- Checks for required imports
- Ensures setUp() and test_*() methods exist
- Verifies proper test structure

### 3. **License and Documentation**
- Checks for GPL license headers
- Validates author information
- Ensures docstrings are present
- Verifies proper code documentation

### 4. **PowerPC and OS-Specific Checks**
- Identifies PowerPC-specific code
- Validates RHEL and SUSE compatibility
- Checks for proper architecture handling

### 5. **Code Owner Detection**
- Automatically identifies file owners from git history
- Suggests appropriate reviewers
- Adds contributors as reviewers

### 6. **Test Log Requirements**
- Requests test execution logs
- Requires logs from both RHEL and SUSE
- Validates test results before merge

### 7. **Commit Message Validation**
- Checks for proper commit message format
- Ensures Signed-off-by is present
- Validates message length and structure

## How It Works

### Trigger Events
The automated review runs on:
- New pull request opened
- Pull request synchronized (new commits pushed)
- Pull request reopened

### Review Process

1. **Code Checkout**: The system checks out the PR code
2. **Dependency Installation**: Installs required Python packages
3. **Pylint Execution**: Runs pylint with project-specific rules
4. **File Analysis**: Analyzes each changed file for:
   - Avocado framework compliance
   - Code quality issues
   - Documentation completeness
   - OS/Architecture compatibility
5. **Code Owner Detection**: Identifies contributors from git history
6. **Review Summary Generation**: Creates comprehensive review report
7. **Comment Posting**: Posts review summary as PR comment
8. **Reviewer Assignment**: Suggests appropriate reviewers

## Review Output

The automated review generates a comprehensive summary including:

### Critical Issues (❌)
Issues that must be fixed before merging:
- Missing required imports
- Incorrect test class structure
- Missing license headers
- Commit message format violations

### Warnings (⚠️)
Issues that should be addressed:
- Missing author information
- Missing docstrings
- Missing parameter data directories

### Suggestions (💡)
Recommendations for improvement:
- Architecture-specific considerations
- OS compatibility enhancements
- Best practice recommendations

### Code Owners (👥)
List of suggested reviewers based on:
- Git commit history
- File contribution frequency
- Domain expertise

### Test Log Requirements (📋)
Specific requirements for test execution:
- Required OS platforms (RHEL, SUSE)
- Required architecture (PowerPC)
- Expected log contents

## For Contributors

### Before Submitting a PR

1. **Run Local Checks**
   ```bash
   # Install dependencies
   pip install -r requirements-travis.txt
   
   # Run pylint
   inspekt checkall --disable-lint W,R,C,E1002,E1101,E1103,E1120,F0401,I0011,E0203,E711,W605,E721 --no-license-check
   inspekt indent
   inspekt style
   ```

2. **Ensure Proper Test Structure**
   ```python
   from avocado import Test
   
   class MyTest(Test):
       """Test description"""
       
       def setUp(self):
           """Setup test environment"""
           pass
       
       def test_something(self):
           """Test specific functionality"""
           pass
   ```

3. **Add License Header**
   ```python
   #!/usr/bin/env python
   
   # This program is free software; you can redistribute it and/or modify
   # it under the terms of the GNU General Public License as published by
   # the Free Software Foundation; either version 2 of the License, or
   # (at your option) any later version.
   #
   # Copyright: YEAR Your Organization
   # Author: Your Name <your.email@example.com>
   ```

4. **Use Proper Commit Messages**
   ```
   Short description (max 72 chars)
   
   Detailed explanation of the changes made.
   Why the changes were necessary.
   Any relevant context or background.
   
   Signed-off-by: Your Name <your.email@example.com>
   ```

5. **Provide Test Logs**
   - Execute tests on RHEL PowerPC
   - Execute tests on SUSE PowerPC
   - Include full test output in PR description

### Responding to Review Comments

1. **Address Critical Issues**: Fix all ❌ issues before requesting re-review
2. **Consider Warnings**: Address ⚠️ warnings or explain why they can't be fixed
3. **Review Suggestions**: Consider 💡 suggestions for code improvement
4. **Add Reviewers**: Add suggested code owners as reviewers
5. **Provide Test Logs**: Upload test execution logs as requested

## For Maintainers

### Review Workflow

1. **Automated Review Runs**: System automatically reviews new PRs
2. **Review Summary Posted**: Check the automated review comment
3. **Manual Review**: Perform additional manual review as needed
4. **Request Changes**: If issues found, request changes from contributor
5. **Verify Test Logs**: Ensure test logs are provided for both OS platforms
6. **Approve and Merge**: Once all checks pass and logs provided, merge PR

### Configuration

The review system can be configured via `.github/scripts/review_config.json`:

```json
{
  "review_rules": {
    "require_license_header": true,
    "require_author_info": true,
    "require_docstrings": true,
    "require_test_logs": true,
    "require_signed_off_by": true
  },
  "test_requirements": {
    "required_os": ["RHEL", "SUSE"],
    "required_arch": ["PowerPC", "ppc64le"]
  }
}
```

### Manual Override

If the automated review flags false positives:
1. Add a comment explaining why the issue can be ignored
2. Use maintainer judgment to override automated checks
3. Document the decision in the PR comments

## Troubleshooting

### Common Issues

**Issue**: Automated review not running
- **Solution**: Check GitHub Actions permissions and secrets

**Issue**: False positive pylint errors
- **Solution**: Update `.github/scripts/review_config.json` to disable specific checks

**Issue**: Code owner detection not working
- **Solution**: Ensure git history is properly fetched (fetch-depth: 0)

**Issue**: Review comment not posted
- **Solution**: Verify GITHUB_TOKEN has write permissions for pull-requests

## Architecture

### Components

1. **GitHub Actions Workflow** (`.github/workflows/pr_review_automation.yml`)
   - Triggers on PR events
   - Sets up environment
   - Runs review script

2. **Review Script** (`.github/scripts/automated_reviewer.py`)
   - Main review logic
   - File analysis
   - Summary generation

3. **Configuration** (`.github/scripts/review_config.json`)
   - Review rules
   - Test requirements
   - Notification settings

4. **PR Template** (`.github/PULL_REQUEST_TEMPLATE.md`)
   - Guides contributors
   - Ensures required information

### Data Flow

```
PR Event → GitHub Actions → Review Script → Analysis → Summary → PR Comment
                                ↓
                          Code Owner Detection → Reviewer Assignment
```

## Best Practices

### For Contributors
1. Run local checks before submitting PR
2. Follow avocado framework guidelines
3. Provide comprehensive test logs
4. Use proper commit message format
5. Respond promptly to review comments

### For Maintainers
1. Review automated summary first
2. Verify test logs are comprehensive
3. Check for PowerPC-specific considerations
4. Ensure OS compatibility (RHEL/SUSE)
5. Validate manual testing when needed

## Support

For issues or questions about the automated review system:
- Open an issue in the repository
- Contact maintainers on IRC: #avocadoTest on irc.oftc.net
- Review documentation in this guide

## Future Enhancements

Planned improvements:
- Integration with CI/CD for automatic test execution
- Enhanced code owner detection with GitHub teams
- Automatic test result parsing and validation
- Integration with external testing infrastructure
- Machine learning-based code review suggestions

---

**Last Updated**: 2026-02-26
**Version**: 1.0