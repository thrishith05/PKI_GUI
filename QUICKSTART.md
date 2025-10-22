# Quick Start Guide - Mini PKI System

## Installation (One-Time Setup)

```bash
# Install required dependencies
pip install cryptography

# Or use the requirements file
pip install -r requirements.txt
```

## Running the Application

```bash
python main.py
# or
python3 main.py
```

## Quick Demo Workflow

Follow these steps to see the complete PKI system in action:

### Step 1: Create Root CA (Certificate Authority)
1. Click **"Generate CA"** button
2. Wait for success message
3. Check the log - you'll see the CA certificate details including the serial number

**What happened?**
- Created a self-signed Root CA certificate
- Generated a 2048-bit RSA key pair
- Stored certificate in database

### Step 2: Generate Server Certificate
1. Click **"Generate Server Cert"** button
2. Wait for success message
3. Check the log for server certificate details and serial number

**What happened?**
- Created a server key pair
- Generated a certificate signed by the Root CA
- Certificate is valid for 1 year
- Stored in database

### Step 3: Verify the Certificate
1. Click **"Verify Certificate"** button
2. Should see "Certificate verification successful!" message

**What happened?**
- Verified the signature using CA's public key
- Checked validity dates
- Checked revocation status
- Confirmed certificate is trustworthy

### Step 4: List All Certificates
1. Click **"List Certificates"** button
2. View all certificates with their status in the log

**What you'll see:**
- Both Root CA and Server certificates
- Serial numbers, subjects, validity periods
- Current status (VALID/REVOKED)

### Step 5: Test Certificate Revocation
1. Click **"List Certificates"** to find the server certificate serial number
2. Copy the server certificate's serial number (the long number)
3. Click **"Revoke Certificate"** button
4. Paste the serial number
5. Optionally change the revocation reason
6. Click "Revoke"

**What happened?**
- Certificate marked as revoked in database
- Includes revocation date and reason

### Step 6: Verify Revoked Certificate
1. Click **"Verify Certificate"** button again
2. Should now see error: "Certificate has been revoked"

**What happened?**
- Verification now fails because certificate is revoked
- This is how PKI prevents use of compromised certificates

### Step 7: Check Revocation Status
1. Click **"Check Revocation Status"** button
2. Enter the server certificate serial number
3. View detailed revocation information

**What you'll see:**
- Revocation status: REVOKED
- When it was revoked
- Why it was revoked

## Tips

- **Serial Numbers**: These are long numbers like `268367309726915895890172615994906936638`
- **Log Window**: Always check the log for detailed information
- **Fresh Start**: Delete `pki_database.db`, `ca/`, and `server/` folders to start over
- **Certificate Files**: 
  - `ca/ca_cert.pem` - CA certificate (can be shared publicly)
  - `ca/ca_key.pem` - CA private key (MUST be kept secret!)
  - `server/server_cert.pem` - Server certificate (can be shared)
  - `server/server_key.pem` - Server private key (MUST be kept secret!)

## Common Issues

### "Please generate a CA first!"
**Solution**: Click "Generate CA" before trying to generate server certificates

### "Please generate both CA and server certificates first!"
**Solution**: You need both certificates before verification. Generate them in order.

### "Certificate with serial number X not found"
**Solution**: Make sure you copied the exact serial number from the log. Use "List Certificates" to see all serial numbers.

## Files Created

After running the application, you'll see:
```
pki_gui_project/
├── ca/
│   ├── ca_key.pem          ← CA private key
│   └── ca_cert.pem         ← CA certificate
├── server/
│   ├── server_key.pem      ← Server private key
│   └── server_cert.pem     ← Server certificate
└── pki_database.db         ← Certificate database
```

## Understanding the Output

### Certificate Details Format:
```
Subject: C=IN, ST=Telangana, L=Hyderabad, O=My Server, CN=localhost
```
- **C** = Country
- **ST** = State
- **L** = Locality (City)
- **O** = Organization
- **CN** = Common Name (the actual server/domain name)

### Log Prefixes:
- 📄 = Certificate details
- ✅ = Success operation
- ❌ = Error
- ⏳ = Operation in progress
- ℹ️ = Information
- 📋 = Certificate listing
- 🔍 = Status check

## Next Steps

After completing this demo:
1. Read the full README.md for detailed PKI explanations
2. Examine the generated certificate files with OpenSSL:
   ```bash
   openssl x509 -in ca/ca_cert.pem -text -noout
   openssl x509 -in server/server_cert.pem -text -noout
   ```
3. Try generating multiple server certificates
4. Practice the full lifecycle: generate → verify → revoke → verify again

## Learning Objectives Achieved ✓

By following this guide, you've learned:
- [x] How Certificate Authorities work
- [x] Certificate generation and signing
- [x] Certificate verification process
- [x] Certificate revocation and CRL concepts
- [x] X.509 certificate structure
- [x] Public key cryptography in practice

**Enjoy exploring PKI! 🔐**

