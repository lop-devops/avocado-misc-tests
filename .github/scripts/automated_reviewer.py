#!/usr/bin/env python3
"""
Automated PR Review Script for avocado-misc-tests
This script performs comprehensive code review including:
- Pylint compliance checks
- Avocado framework guidelines validation
- Code owner detection
- Test log requirement verification
- Review summary generation
"""

import os
import sys
import json
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import defaultdict

try:
    from github import Github
    import git
except ImportError:
    print("Error: Required packages not installed. Run: pip install PyGithub gitpython")
    sys.exit(1)


class AvocadoTestReviewer:
    """Main class for automated PR review"""

    def __init__(self):
        self.github_token = os.environ.get('GITHUB_TOKEN')
        self.pr_number = int(os.environ.get('PR_NUMBER', 0))
        self.repo_name = os.environ.get('REPO_NAME')
        self.base_sha = os.environ.get('BASE_SHA')
        self.head_sha = os.environ.get('HEAD_SHA')
        
        if not all([self.github_token, self.pr_number, self.repo_name]):
            raise ValueError("Missing required environment variables")
        
        self.gh = Github(self.github_token)
        self.repo = self.gh.get_repo(self.repo_name)
        self.pr = self.repo.get_pull(self.pr_number)
        self.git_repo = git.Repo('.')
        
        self.review_issues = []
        self.review_warnings = []
        self.review_suggestions = []
        self.code_owners = {}
        self.changed_files = []

    def get_changed_files(self) -> List[str]:
        """Get list of changed files in the PR"""
        files = self.pr.get_files()
        self.changed_files = [f.filename for f in files]
        return self.changed_files

    def detect_code_owners(self) -> Dict[str, List[str]]:
        """Detect code owners based on git history"""
        print("Detecting code owners...")
        owners = defaultdict(lambda: defaultdict(int))
        
        for file_path in self.changed_files:
            if not file_path.endswith('.py'):
                continue
            
            try:
                # Get commit history for the file
                commits = list(self.git_repo.iter_commits(
                    paths=file_path, 
                    max_count=50
                ))
                
                for commit in commits:
                    author = commit.author.email
                    owners[file_path][author] += 1
                
                # Sort by contribution count
                if file_path in owners:
                    sorted_owners = sorted(
                        owners[file_path].items(),
                        key=lambda x: x[1],
                        reverse=True
                    )
                    self.code_owners[file_path] = [email for email, _ in sorted_owners[:3]]
            except Exception as e:
                print(f"Warning: Could not get history for {file_path}: {e}")
        
        return self.code_owners

    def check_avocado_imports(self, file_path: str, content: str) -> List[str]:
        """Check if file has proper Avocado imports"""
        issues = []
        
        if not file_path.endswith('.py'):
            return issues
        
        # Check for Test class import
        if 'class ' in content and 'Test):' in content:
            if 'from avocado import Test' not in content:
                issues.append(f"Missing 'from avocado import Test' import in {file_path}")
        
        return issues

    def check_test_class_structure(self, file_path: str, content: str) -> List[str]:
        """Validate Avocado test class structure"""
        issues = []
        
        if not file_path.endswith('.py'):
            return issues
        
        # Check for proper test class inheritance
        test_class_pattern = r'class\s+(\w+)\(Test\):'
        matches = re.findall(test_class_pattern, content)
        
        if matches:
            # Check for setUp method
            if 'def setUp(self)' not in content:
                issues.append(f"Test class in {file_path} should have setUp() method")
            
            # Check for at least one test method
            if not re.search(r'def\s+test_\w+\(self', content):
                issues.append(f"Test class in {file_path} should have at least one test_* method")
        
        return issues

    def check_license_header(self, file_path: str, content: str) -> List[str]:
        """Check for proper license header"""
        issues = []
        
        if not file_path.endswith('.py'):
            return issues
        
        lines = content.split('\n')
        if len(lines) < 10:
            return issues
        
        header = '\n'.join(lines[:20])
        
        if 'GNU General Public License' not in header and 'GPL' not in header:
            issues.append(f"Missing GPL license header in {file_path}")
        
        return issues

    def check_author_info(self, file_path: str, content: str) -> List[str]:
        """Check for author information"""
        warnings = []
        
        if not file_path.endswith('.py'):
            return warnings
        
        if 'Author:' not in content and 'author' not in content.lower():
            warnings.append(f"Consider adding author information in {file_path}")
        
        return warnings

    def check_docstrings(self, file_path: str, content: str) -> List[str]:
        """Check for proper docstrings"""
        warnings = []
        
        if not file_path.endswith('.py'):
            return warnings
        
        # Check class docstrings
        class_pattern = r'class\s+\w+.*?:\s*\n\s*"""'
        if re.search(r'class\s+\w+.*?:', content):
            if not re.search(class_pattern, content):
                warnings.append(f"Test class in {file_path} should have docstring")
        
        return warnings

    def check_powerpc_specific(self, file_path: str, content: str) -> List[str]:
        """Check for PowerPC-specific considerations"""
        suggestions = []
        
        # Check if test uses architecture-specific features
        if any(keyword in content.lower() for keyword in ['power', 'ppc', 'powerpc', 'lpar', 'dlpar']):
            if '@skipUnless' not in content and '@skipIf' not in content:
                suggestions.append(
                    f"{file_path}: Consider adding architecture checks for PowerPC-specific tests"
                )
        
        return suggestions

    def check_os_compatibility(self, file_path: str, content: str) -> List[str]:
        """Check for OS compatibility considerations"""
        suggestions = []
        
        # Check for distro detection
        if 'distro.detect()' in content or 'SoftwareManager' in content:
            if 'rhel' in content.lower() or 'suse' in content.lower():
                # Good - OS-specific handling present
                pass
            else:
                suggestions.append(
                    f"{file_path}: Ensure test handles both RHEL and SUSE distributions"
                )
        
        return suggestions

    def check_test_parameters(self, file_path: str, content: str) -> List[str]:
        """Check for proper parameter handling"""
        warnings = []
        
        if 'self.params.get(' in content:
            # Check if .py.data directory exists
            data_dir = Path(file_path).parent / f"{Path(file_path).name}.data"
            if not data_dir.exists():
                warnings.append(
                    f"{file_path}: Test uses parameters but {data_dir.name}/ directory not found"
                )
        
        return warnings

    def analyze_file(self, file_path: str) -> None:
        """Perform comprehensive analysis of a single file"""
        try:
            file_obj = self.repo.get_contents(file_path, ref=self.head_sha)
            content = file_obj.decoded_content.decode('utf-8')
        except Exception as e:
            print(f"Warning: Could not read {file_path}: {e}")
            return
        
        # Run all checks
        self.review_issues.extend(self.check_avocado_imports(file_path, content))
        self.review_issues.extend(self.check_test_class_structure(file_path, content))
        self.review_issues.extend(self.check_license_header(file_path, content))
        
        self.review_warnings.extend(self.check_author_info(file_path, content))
        self.review_warnings.extend(self.check_docstrings(file_path, content))
        self.review_warnings.extend(self.check_test_parameters(file_path, content))
        
        self.review_suggestions.extend(self.check_powerpc_specific(file_path, content))
        self.review_suggestions.extend(self.check_os_compatibility(file_path, content))

    def check_commit_messages(self) -> List[str]:
        """Validate commit message format"""
        issues = []
        commits = self.pr.get_commits()
        
        for commit in commits:
            message = commit.commit.message
            lines = message.split('\n')
            
            # Check message length
            if len(lines) < 3:
                issues.append(
                    f"Commit {commit.sha[:7]}: Message too short (should be at least 3 lines)"
                )
            
            # Check for Signed-off-by
            if 'Signed-off-by:' not in message:
                issues.append(
                    f"Commit {commit.sha[:7]}: Missing 'Signed-off-by:' (use git commit -s)"
                )
            
            # Check header length
            if lines and len(lines[0]) > 72:
                issues.append(
                    f"Commit {commit.sha[:7]}: Header too long (max 72 characters)"
                )
        
        return issues

    def request_test_logs(self) -> str:
        """Generate request for test logs"""
        test_files = [f for f in self.changed_files if f.endswith('.py')]
        
        if not test_files:
            return ""
        
        message = "\n## 📋 Test Execution Required\n\n"
        message += "Before merging, please provide test execution logs for:\n\n"
        
        for test_file in test_files:
            message += f"- `{test_file}`\n"
        
        message += "\n**Required test environments:**\n"
        message += "- ✅ RHEL (Red Hat Enterprise Linux) on PowerPC\n"
        message += "- ✅ SUSE Linux Enterprise Server on PowerPC\n\n"
        message += "Please attach test logs showing:\n"
        message += "1. Test execution output\n"
        message += "2. PASS/FAIL status\n"
        message += "3. System information (OS version, architecture)\n"
        
        return message

    def generate_review_summary(self) -> str:
        """Generate comprehensive review summary"""
        summary = "# 🤖 Automated PR Review Summary\n\n"
        summary += f"**PR #{self.pr_number}**: {self.pr.title}\n"
        summary += f"**Author**: @{self.pr.user.login}\n"
        summary += f"**Files Changed**: {len(self.changed_files)}\n\n"
        
        # Critical Issues
        if self.review_issues:
            summary += "## ❌ Critical Issues\n\n"
            for issue in self.review_issues:
                summary += f"- {issue}\n"
            summary += "\n"
        
        # Warnings
        if self.review_warnings:
            summary += "## ⚠️ Warnings\n\n"
            for warning in self.review_warnings:
                summary += f"- {warning}\n"
            summary += "\n"
        
        # Suggestions
        if self.review_suggestions:
            summary += "## 💡 Suggestions\n\n"
            for suggestion in self.review_suggestions:
                summary += f"- {suggestion}\n"
            summary += "\n"
        
        # Code Owners
        if self.code_owners:
            summary += "## 👥 Suggested Reviewers (Code Owners)\n\n"
            summary += "Based on git history, the following people have contributed to the modified files:\n\n"
            
            all_owners = set()
            for file_path, owners in self.code_owners.items():
                summary += f"**{file_path}**:\n"
                for owner in owners[:2]:  # Top 2 contributors
                    summary += f"- {owner}\n"
                    all_owners.add(owner)
                summary += "\n"
            
            summary += "**Recommended action**: Add these contributors as reviewers.\n\n"
        
        # Pylint Results
        if os.path.exists('lint_results.txt'):
            with open('lint_results.txt', 'r') as f:
                lint_output = f.read()
            
            if 'error' in lint_output.lower() or 'fail' in lint_output.lower():
                summary += "## 🔍 Pylint Check Results\n\n"
                summary += "```\n"
                summary += lint_output[-1000:]  # Last 1000 chars
                summary += "\n```\n\n"
        
        # Test logs request
        summary += self.request_test_logs()
        
        # Commit message check
        commit_issues = self.check_commit_messages()
        if commit_issues:
            summary += "\n## 📝 Commit Message Issues\n\n"
            for issue in commit_issues:
                summary += f"- {issue}\n"
            summary += "\n"
        
        # Overall status
        summary += "\n## 📊 Review Status\n\n"
        if self.review_issues:
            summary += "**Status**: ❌ Changes Required\n\n"
            summary += "Please address the critical issues before merging.\n"
        elif self.review_warnings:
            summary += "**Status**: ⚠️ Review Recommended\n\n"
            summary += "Please review the warnings and consider addressing them.\n"
        else:
            summary += "**Status**: ✅ Looks Good\n\n"
            summary += "No critical issues found. Please ensure test logs are provided.\n"
        
        summary += "\n---\n"
        summary += "*This is an automated review. Human review is still required.*\n"
        
        return summary

    def post_review_comment(self, summary: str) -> None:
        """Post review summary as PR comment"""
        try:
            # Check if we already posted a review
            comments = self.pr.get_issue_comments()
            bot_comment = None
            
            for comment in comments:
                if '🤖 Automated PR Review Summary' in comment.body:
                    bot_comment = comment
                    break
            
            if bot_comment:
                # Update existing comment
                bot_comment.edit(summary)
                print("Updated existing review comment")
            else:
                # Create new comment
                self.pr.create_issue_comment(summary)
                print("Posted new review comment")
        
        except Exception as e:
            print(f"Error posting comment: {e}")

    def add_reviewers(self) -> None:
        """Add code owners as reviewers"""
        if not self.code_owners:
            return
        
        # Collect unique owner emails
        all_owners = set()
        for owners in self.code_owners.values():
            all_owners.update(owners)
        
        # Try to find GitHub usernames from emails
        reviewers = []
        for email in all_owners:
            try:
                # This is a simplified approach - in production, you'd need
                # a mapping of emails to GitHub usernames
                username = email.split('@')[0]
                reviewers.append(username)
            except:
                pass
        
        # Save to file for manual review
        with open('code_owners.json', 'w') as f:
            json.dump({
                'owners_by_file': self.code_owners,
                'suggested_reviewers': list(all_owners)
            }, f, indent=2)
        
        print(f"Suggested reviewers saved to code_owners.json")

    def run_review(self) -> None:
        """Execute the complete review process"""
        print(f"Starting automated review for PR #{self.pr_number}")
        
        # Get changed files
        self.get_changed_files()
        print(f"Found {len(self.changed_files)} changed files")
        
        # Detect code owners
        self.detect_code_owners()
        
        # Analyze each file
        for file_path in self.changed_files:
            print(f"Analyzing {file_path}...")
            self.analyze_file(file_path)
        
        # Generate review summary
        summary = self.generate_review_summary()
        
        # Save summary to file
        with open('review_summary.md', 'w') as f:
            f.write(summary)
        
        print("\nReview Summary:")
        print(summary)
        
        # Post comment to PR
        self.post_review_comment(summary)
        
        # Add reviewers
        self.add_reviewers()
        
        print("\nReview completed successfully!")


def main():
    """Main entry point"""
    try:
        reviewer = AvocadoTestReviewer()
        reviewer.run_review()
    except Exception as e:
        print(f"Error during review: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

# Made with Bob
