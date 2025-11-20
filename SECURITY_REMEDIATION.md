# Security Remediation - Exposed Service Account Credential

## 🚨 CRITICAL SECURITY INCIDENT

A Google Cloud service account key was exposed publicly on GitHub and has been disabled by Google.

**Exposed Credential:**
- Service Account: `chroma-deployer@cds-capston.iam.gserviceaccount.com`
- Key ID: `24a6a5a3ce75a222dd975367a348b84c75369154`
- File: `cds-capston-24a6a5a3ce75.json`

## Immediate Actions Required

### 1. ✅ Delete Local Credential File (COMPLETED)
The exposed credential file has been deleted from the local repository.

### 2. Rotate the Service Account Credential (REQUIRED)

**In Google Cloud Console:**

1. Log in to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to **IAM & Admin** → **Service Accounts**
3. Find the service account: `chroma-deployer@cds-capston.iam.gserviceaccount.com`
4. Click on the service account
5. Go to the **Keys** tab
6. Delete the old key (ID: `24a6a5a3ce75a222dd975367a348b84c75369154`) if it still exists
7. Create a new key:
   - Click **Add Key** → **Create new key**
   - Choose **JSON** format
   - Download the new key file

### 3. Remove Credential from Git History (REQUIRED)

The credential file was committed to GitHub. Even though it's now in `.gitignore`, it still exists in git history.

**Option A: Remove from Recent History (Recommended for Public Repos)**

```bash
# Remove file from git history (rewrites history)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch cds-capston-*.json" \
  --prune-empty --tag-name-filter cat -- --all

# Force push to remote (WARNING: This rewrites history)
git push origin --force --all
git push origin --force --tags
```

**Option B: Use BFG Repo-Cleaner (Faster Alternative)**

```bash
# Install BFG (requires Java)
# brew install bfg  # on macOS

# Remove the credential file
bfg --delete-files cds-capston-*.json

# Clean up and push
git reflog expire --expire=now --all
git gc --prune=now --aggressive
git push origin --force --all
```

**⚠️ WARNING:** Force pushing rewrites git history. Coordinate with your team first if this is a shared repository.

**Option C: If Repository is Public - Consider Making New Repository**

If the credential was exposed for a long time, consider creating a new private repository and migrating code without the credential file.

### 4. Review Google Cloud Activity Logs

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to **Logging** → **Logs Explorer**
3. Review activity for the service account since the exposure
4. Check for any unauthorized access or usage
5. Look for the abuse notification mentioned in Google's email

### 5. Secure New Credential

**NEVER commit credential files to git!**

1. Store the new credential file outside the repository:
   ```bash
   # Example: Store in home directory
   mkdir -p ~/.gcp-credentials
   mv ~/Downloads/cds-capston-NEW-KEY.json ~/.gcp-credentials/
   chmod 600 ~/.gcp-credentials/cds-capston-NEW-KEY.json
   ```

2. Use environment variables (current setup already supports this):
   ```bash
   # In .env file (which is already in .gitignore)
   GOOGLE_APPLICATION_CREDENTIALS=/path/to/secure/location/cds-capston-NEW-KEY.json
   GCP_BUCKET_NAME=your-bucket-name
   ```

3. For production deployments, use:
   - **Google Cloud Secret Manager** (recommended)
   - **Environment variables** in deployment platform
   - **Workload Identity** for GCP-hosted services (no keys needed)

### 6. Update .env File

Ensure your `.env` file points to the new credential:

```bash
# .env (already in .gitignore)
GOOGLE_APPLICATION_CREDENTIALS=/path/to/new/credential/file.json
GCP_BUCKET_NAME=your-bucket-name
```

### 7. Verify .gitignore Protection

The `.gitignore` already includes:
```
*.json
cds-capston-*.json
```

**Double-check before committing:**
```bash
git status
git check-ignore cds-capston-*.json  # Should show the file is ignored
```

## Prevention Best Practices

### ✅ DO:
- Use environment variables for credentials
- Store credentials outside the repository
- Use `.gitignore` to exclude credential files
- Use Google Cloud Secret Manager for production
- Use Workload Identity when running on GCP
- Rotate credentials regularly
- Use least-privilege IAM roles

### ❌ DON'T:
- Commit credential files to git
- Hardcode credentials in code
- Share credentials via email/chat
- Store credentials in public cloud storage without encryption
- Use service account keys when Workload Identity is available

## Current Code Setup

The codebase already uses the secure approach:

- `sync_to_gcp.py` uses `GOOGLE_APPLICATION_CREDENTIALS` environment variable
- No hardcoded credential paths in code
- `.env` file is in `.gitignore`

## Status Checklist

- [x] Deleted credential file from local filesystem
- [x] `.gitignore` includes credential file patterns
- [ ] Created new service account key in Google Cloud Console
- [ ] Removed credential from git history (see step 3)
- [ ] Reviewed Google Cloud activity logs
- [ ] Updated `.env` with new credential path
- [ ] Verified no other credentials are exposed
- [ ] Notified team members if repository is shared

## References

- [Google Cloud IAM Best Practices](https://cloud.google.com/iam/docs/using-iam-securely)
- [Service Account Key Security](https://cloud.google.com/iam/docs/best-practices-service-accounts)
- [GitHub Security Guide](https://docs.github.com/en/code-security/secret-scanning)

## Support

If you have questions about this security incident, contact:
- Google Cloud Support (for credential rotation and account security)
- Your security team (for organizational policies)

