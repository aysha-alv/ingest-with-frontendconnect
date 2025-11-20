# IAM Review and Security Actions

## Current Service Account: `chroma-deployer@cds-capston.iam.gserviceaccount.com`

### Current Roles (VERY BROAD - Security Risk)
- **Compute Admin** - Full control over Compute Engine resources
- **Compute Network Admin** - Full control over networking
- **Service Account User** - Can impersonate other service accounts
- **Storage Admin** - Full control over Cloud Storage

### ⚠️ Security Concerns

The exposed service account has **excessive permissions**. If the credential was compromised, an attacker could:
- Create/modify/delete compute instances
- Modify network configurations
- Access all storage buckets
- Impersonate other service accounts

## Immediate Actions Required

### 1. Rotate the Credential (URGENT)

**Steps:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to **IAM & Admin** → **Service Accounts**
3. Find: `chroma-deployer@cds-capston.iam.gserviceaccount.com`
4. Click on the service account
5. Go to **Keys** tab
6. **Delete** the old key (ID: `24a6a5a3ce75a222dd975367a348b84c75369154`)
7. Click **Add Key** → **Create new key** → **JSON**
8. Download and store securely (NOT in the repository)

### 2. Review Activity Logs (URGENT)

Check for unauthorized access:

1. Go to **Logging** → **Logs Explorer**
2. Filter by:
   - **Resource type**: `gce_instance` or `gcs_bucket`
   - **Principal**: `chroma-deployer@cds-capston.iam.gserviceaccount.com`
   - **Time range**: Since the credential was exposed
3. Look for:
   - Unusual API calls
   - Resource creation/deletion
   - Data access patterns
   - Failed authentication attempts

### 3. Reduce Permissions (RECOMMENDED)

The current permissions are too broad. Based on your codebase usage, you likely only need:

**For GCP Storage operations (`sync_to_gcp.py`):**
- `roles/storage.objectAdmin` or `roles/storage.objectCreator` + `roles/storage.objectViewer`
- **NOT** `roles/storage.admin` (gives access to ALL buckets)

**If you need Compute Engine access:**
- `roles/compute.instanceAdmin.v1` (for specific instances)
- **NOT** `roles/compute.admin` (gives access to ALL compute resources)

**Remove unnecessary roles:**
- `roles/compute.networkAdmin` - Only if you're not managing networks
- `roles/iam.serviceAccountUser` - Only if you're not impersonating other accounts

**Recommended Minimal Permissions:**
```
roles/storage.objectAdmin          # For bucket operations
roles/storage.objectViewer         # For reading objects
```

**Steps to reduce permissions:**
1. Go to **IAM & Admin** → **IAM**
2. Find `chroma-deployer@cds-capston.iam.gserviceaccount.com`
3. Click **Edit** (pencil icon)
4. Remove unnecessary roles
5. Add only the minimal roles needed
6. Click **Save**

### 4. Create a New Service Account (BEST PRACTICE)

Instead of reusing the exposed account, create a new one with minimal permissions:

1. Go to **IAM & Admin** → **Service Accounts**
2. Click **Create Service Account**
3. Name: `chroma-deployer-v2` or `gcp-sync-service`
4. Description: "Service account for GCP storage sync operations"
5. Click **Create and Continue**
6. Grant only necessary roles:
   - `Storage Object Admin` (for your specific bucket)
   - `Storage Object Viewer` (for reading)
7. Click **Done**
8. Create a new key for this account
9. Update your `.env` file to use the new credential

### 5. Use Workload Identity (BEST PRACTICE - No Keys Needed)

If you're running on Google Cloud (Cloud Run, GCE, GKE), use Workload Identity instead of service account keys:

**Benefits:**
- No keys to manage or rotate
- Automatic credential rotation
- More secure

**Setup:**
1. Enable Workload Identity on your service
2. Bind the service account to your workload
3. Remove the need for `GOOGLE_APPLICATION_CREDENTIALS` entirely

## Current Project IAM Overview

### Service Accounts in Project:
- `794803318556-compute@developer.gserviceaccount.com` - Compute Engine default
- `cds-capston@appspot.gserviceaccount.com` - App Engine default
- `chroma-deployer@cds-capston.iam.gserviceaccount.com` - **EXPOSED - NEEDS ROTATION**

### Human Users:
- Multiple owners with full project access
- Consider reviewing if all owners are necessary

## Action Checklist

### Immediate (Today):
- [ ] Rotate `chroma-deployer` service account key
- [ ] Review Cloud Logging for unauthorized activity
- [ ] Check for any resources created by the exposed credential
- [ ] Download new key and store securely

### Short-term (This Week):
- [ ] Reduce permissions on `chroma-deployer` service account
- [ ] Create new service account with minimal permissions
- [ ] Update code to use new service account
- [ ] Remove old service account key from git history
- [ ] Test GCP operations with new credentials

### Long-term (Best Practices):
- [ ] Implement Workload Identity for cloud-hosted services
- [ ] Use Google Cloud Secret Manager for credential storage
- [ ] Set up credential rotation automation
- [ ] Review all service account permissions
- [ ] Implement least-privilege access policies
- [ ] Set up monitoring/alerts for unusual service account activity

## Code Updates Needed

After rotating credentials, update your `.env` file:

```bash
# .env (already in .gitignore)
GOOGLE_APPLICATION_CREDENTIALS=/path/to/new/credential/file.json
GCP_BUCKET_NAME=your-bucket-name
```

**Never commit this file!** It's already in `.gitignore`.

## Testing After Rotation

1. Test GCP sync operations:
   ```bash
   python sync_to_gcp.py list
   ```

2. Verify bucket access:
   ```bash
   python sync_to_gcp.py upload
   ```

3. Check for permission errors in logs

## Security Best Practices Going Forward

1. **Principle of Least Privilege**: Grant only the minimum permissions needed
2. **No Keys in Git**: Always use environment variables or Secret Manager
3. **Regular Rotation**: Rotate credentials every 90 days
4. **Monitor Access**: Set up alerts for service account usage
5. **Use Workload Identity**: When possible, avoid service account keys entirely
6. **Separate Accounts**: Use different service accounts for different purposes

## References

- [Service Account Best Practices](https://cloud.google.com/iam/docs/best-practices-service-accounts)
- [IAM Roles Reference](https://cloud.google.com/iam/docs/understanding-roles)
- [Workload Identity](https://cloud.google.com/kubernetes-engine/docs/how-to/workload-identity)

