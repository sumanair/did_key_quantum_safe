# Migration Guide: Classical to Quantum-Safe did:key

## Executive Summary

This guide provides step-by-step instructions for migrating from classical (Ed25519/ECDSA) did:key implementations to quantum-safe alternatives.

**Timeline (Recommendation)**: Add PQC support now (2024–2026), require PQC for new credentials by 2028–2029, and plan Ed25519 deprecation post-2030 for critical systems.

**Strategy**: Gradual migration with hybrid mode as intermediate step (Ed25519 + Dilithium2) to maintain security if either algorithm remains secure.

**Adoption Guidance**: Adopt Hybrid (e.g., Ed25519 + Dilithium2) or PQC-only immediately for any credentials intended to remain secure beyond 2030, and plan full transition to PQC by 2028–2029.

## Migration Overview

### Three-Phase Approach

```
Phase 1: Preparation (3-6 months)
├─ Assess current usage
├─ Identify critical systems
├─ Plan migration strategy
└─ Set up development environment

Phase 2: Implementation (6-12 months)
├─ Add PQC library support
├─ Implement hybrid mode
├─ Test thoroughly
└─ Deploy to staging

Phase 3: Rollout (12-24 months)
├─ Pilot with select users
├─ Gradual production deployment
├─ Monitor and optimize
└─ Complete transition
```

## Phase 1: Preparation

### Step 1.1: Assessment

**Identify all did:key usage:**

```bash
# Search codebase for did:key references
grep -r "did:key" .
grep -r "Ed25519" .
grep -r "generate.*key" .
```

**Document current implementation:**
- Which cryptographic libraries are used?
- Where are keys generated?
- Where are keys stored?
- What is the key lifecycle?
- How long do credentials need to remain valid?

### Step 1.2: Risk Analysis

**Calculate quantum risk using Mosca's Theorem:**

```
x + y > z

Where:
x = Time required to migrate
y = Shelf life of data
z = Time until quantum threat

Example:
Migration time: 2 years
Data shelf life: 10 years
Quantum threat: 2030 (4 years from 2026)

Risk: 2 + 10 = 12 > 4  → HIGH RISK, migrate now!
```

**Classify systems:**

| System | Data Lifetime | Quantum Risk | Migration Priority |
|--------|--------------|--------------|-------------------|
| Session auth | Hours-Days | Low | P3 |
| User credentials | 1-2 years | Medium | P2 |
| VCs | 5-10 years | High | P1 |
| Legal docs | 10+ years | **Critical** | **P0** |
| Medical records | Lifetime | **Critical** | **P0** |

### Step 1.3: Planning

**Create migration roadmap:**

```
Q1 2026: Assessment and planning
Q2 2026: Development environment setup
Q3 2026: Hybrid implementation
Q4 2026: Internal testing
Q1 2027: Pilot deployment
Q2-Q3 2027: Gradual rollout
Q4 2027: Monitor and optimize
Q1 2028: Complete migration (P0 systems)
```

**Budget considerations:**
- Development time: 200-500 hours
- Testing and QA: 100-200 hours
- Infrastructure upgrades: Storage, bandwidth
- Training: Developer and user education
- Maintenance: Ongoing support

## Phase 2: Implementation

### Step 2.1: Environment Setup

**Install required libraries:**

```bash
# Create project directory
mkdir -p quantum-safe-migration
cd quantum-safe-migration

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install pqcrypto cryptography base58 pytest
```

**Add to requirements.txt:**
```
pqcrypto>=0.1.7
base58>=2.1.1
cryptography>=41.0.0
```

**Consider Enterprise Tooling:**

For production deployments at scale, consider leveraging enterprise-grade frameworks and tooling:
- **IBM Quantum Safe**: Provides enterprise-ready cryptographic libraries, architectural guidance, and migration toolkits for deploying PQC across IT infrastructure
- **Open Quantum Safe (OQS)**: Community-driven project offering liboqs C library and language wrappers for prototyping and integration
- **Cloudflare**: Offers production-tested hybrid PQC approaches in their TLS stack, providing real-world deployment patterns

These platforms have battle-tested implementations and can accelerate migration timelines while reducing implementation risk.

### Step 2.2: Library Integration

**Add quantum-safe DID generation:**

```python
# did_manager.py
from pqcrypto.sign.dilithium2 import generate_keypair, sign, verify
import base58

class DIDManager:
    def __init__(self, use_quantum_safe=False):
        self.quantum_safe = use_quantum_safe
    
    def generate_did(self):
        if self.quantum_safe:
            return self._generate_quantum_safe_did()
        else:
            return self._generate_classical_did()
    
    def _generate_quantum_safe_did(self):
        # Generate Dilithium2 key pair
        public_key, secret_key = generate_keypair()
        
        # Add multicodec prefix for Dilithium2
        multicodec = bytes([0xd1, 0x02])
        multicodec_key = multicodec + public_key
        
        # Encode as base58
        encoded = base58.b58encode(multicodec_key).decode()
        
        return f"did:key:z{encoded}", public_key, secret_key
    
    def _generate_classical_did(self):
        # Existing Ed25519 implementation
        # ... (keep current code)
        pass
```

### Step 2.3: Hybrid Mode Implementation

**Support both algorithms during transition:**

```python
# hybrid_did.py
from cryptography.hazmat.primitives.asymmetric import ed25519
from pqcrypto.sign.dilithium2 import generate_keypair as dilithium_keygen

class HybridDID:
    """DID that signs with both Ed25519 and Dilithium2."""
    
    def __init__(self):
        # Generate both key types
        self.ed_private = ed25519.Ed25519PrivateKey.generate()
        self.ed_public = self.ed_private.public_key()
        
        self.pqc_public, self.pqc_private = dilithium_keygen()
    
    def sign(self, message: bytes):
        """Sign with both algorithms."""
        ed_sig = self.ed_private.sign(message)
        pqc_sig = self._sign_dilithium(message)
        
        return {
            'classical': ed_sig,
            'quantum_safe': pqc_sig
        }
    
    def verify(self, message: bytes, signatures: dict):
        """Verify both signatures."""
        ed_valid = self._verify_ed25519(message, signatures['classical'])
        pqc_valid = self._verify_dilithium(message, signatures['quantum_safe'])
        
        # Both must be valid
        return ed_valid and pqc_valid

    """
    Note: Hybrid is algorithm-agnostic. You may choose any two signature suites (e.g., Ed25519 + Falcon-512, P-256 + Dilithium3) as long as:
    - Both verification methods are published in the DID Document
    - Multicodec prefixes exist for both key types
    - Your proofs can carry two signatures

    Define your verification policy clearly (require both vs accept either) and document it for relying parties to ensure interoperability during the transition.
    """
```

### Step 2.4: Storage Migration

**Update database schemas:**

```sql
-- Old schema
CREATE TABLE dids (
    id SERIAL PRIMARY KEY,
    did TEXT NOT NULL,
    public_key BYTEA NOT NULL,  -- 32 bytes (Ed25519)
    created_at TIMESTAMP
);

-- New schema (backward compatible)
CREATE TABLE dids_v2 (
    id SERIAL PRIMARY KEY,
    did TEXT NOT NULL,
    algorithm TEXT NOT NULL,  -- 'ed25519', 'dilithium2', 'hybrid'
    public_key BYTEA NOT NULL,  -- Variable size
    pqc_public_key BYTEA,  -- For hybrid mode
    created_at TIMESTAMP,
    expires_at TIMESTAMP
);
```

**Migration script:**

```python
# migrate_database.py
def migrate_dids():
    """Migrate existing DIDs to new schema."""
    
    # Copy existing data
    old_dids = fetch_all_dids()
    
    for did_record in old_dids:
        # Existing DIDs remain as ed25519
        insert_into_v2(
            did=did_record['did'],
            algorithm='ed25519',
            public_key=did_record['public_key'],
            pqc_public_key=None
        )
    
    # New DIDs will use dilithium2 or hybrid
```

### Step 2.5: API Updates

**Version your API:**

```python
# api/v2/did.py
from fastapi import APIRouter, Query

router = APIRouter()

@router.post("/did/create")
async def create_did(
    algorithm: str = Query("hybrid", enum=["ed25519", "dilithium2", "hybrid"])
):
    """Create new DID with specified algorithm."""
    
    if algorithm == "hybrid":
        did = create_hybrid_did()
    elif algorithm == "dilithium2":
        did = create_quantum_safe_did()
    else:
        did = create_classical_did()
    
    return {
        "did": did,
        "algorithm": algorithm,
        "quantum_safe": algorithm != "ed25519"
    }

@router.post("/verify")
async def verify_signature(
    did: str,
    message: str,
    signature: str
):
    """Verify signature (auto-detect algorithm)."""
    
    # Parse DID to determine algorithm
    algorithm = parse_did_algorithm(did)
    
    if algorithm == "dilithium2":
        return verify_dilithium(did, message, signature)
    elif algorithm == "hybrid":
        return verify_hybrid(did, message, signature)
    else:
        return verify_ed25519(did, message, signature)
```

### Step 2.6: Testing

**Comprehensive test suite:**

```python
# test_migration.py
import pytest

class TestMigration:
    def test_backward_compatibility(self):
        """Old Ed25519 DIDs still work."""
        old_did = "did:key:z6Mkk..."
        # Should still verify correctly
        assert verify_signature(old_did, message, sig)
    
    def test_new_quantum_safe_dids(self):
        """New Dilithium2 DIDs work."""
        new_did = create_quantum_safe_did()
        assert new_did.startswith("did:key:z")
        assert is_quantum_safe(new_did)
    
    def test_hybrid_mode(self):
        """Hybrid DIDs verify with both algorithms."""
        hybrid_did = create_hybrid_did()
        message = b"test"
        sigs = hybrid_did.sign(message)
        
        assert verify_ed25519(sigs['classical'])
        assert verify_dilithium(sigs['quantum_safe'])
    
    def test_cross_version_compatibility(self):
        """v1 client can at least parse v2 DIDs."""
        v2_did = create_quantum_safe_did()
        # Should not crash, even if can't verify
        assert parse_did(v2_did) is not None
```

## Phase 3: Rollout

### Step 3.1: Pilot Deployment

**Select pilot users:**
- Internal teams first
- Friendly beta testers
- Non-critical systems

**Pilot checklist:**
- [ ] Hybrid mode enabled
- [ ] Monitoring in place
- [ ] Rollback plan ready
- [ ] User feedback mechanism
- [ ] Performance baselines established

**Monitor metrics:**
```python
# Key metrics to track
metrics = {
    'did_creation_time': [],
    'signing_time': [],
    'verification_time': [],
    'storage_used': [],
    'errors': [],
    'user_feedback': []
}
```

### Step 3.2: Gradual Rollout

**Week 1-2: 10% of users**
- Enable hybrid mode for 10%
- Monitor closely for issues
- Gather performance data

**Week 3-4: 25% of users**
- Increase to 25% if stable
- Continue monitoring
- Optimize based on feedback

**Week 5-8: 50% of users**
- Expand to half of user base
- Infrastructure scaling
- Fine-tune performance

**Week 9-12: 100% of users**
- Complete rollout to all users
- All new DIDs use hybrid or PQC
- Classical DIDs still supported

### Step 3.3: Communication

**Notify users:**

```
Subject: Important Security Update: Quantum-Safe DIDs

We're upgrading our identity system to be quantum-safe.

What's changing:
- New DIDs will be longer (technical requirement)
- Improved long-term security
- Existing DIDs continue to work

What you need to do:
- Nothing immediately
- Consider rotating to new quantum-safe DIDs
- Update by [deadline] for continued service

Why we're doing this:
Protecting your identity against future quantum computers.

Learn more: [link to documentation]
```

**Developer documentation:**

```markdown
# Quantum-Safe DID Migration

## For Developers

### Creating New DIDs
```python
# Old way (deprecated)
did = create_did()

# New way
did = create_did(algorithm='hybrid')  # Recommended
did = create_did(algorithm='dilithium2')  # Pure PQC
```

### Verifying Signatures
No changes needed - automatic detection.

### Breaking Changes
- DID length increased (58 → ~1800 chars)
- Signature size increased (64 → ~2420 bytes)
- Update storage and bandwidth allocations

### Timeline
- Now: Hybrid mode available
- Q2 2027: Hybrid mode default
- Q1 2028: PQC required for new credentials
- 2030: Ed25519 deprecated
```

### Step 3.4: Deprecation

**Timeline for classical algorithms:**

```
2026: Quantum-safe available
      └─ Add support for Dilithium/Falcon
      └─ Hybrid mode optional

2027: Quantum-safe recommended
      └─ Hybrid mode becomes default
      └─ Warning for Ed25519-only

2028: Quantum-safe strongly recommended
      └─ Require PQC for long-lived credentials
      └─ Ed25519 allowed only for short-lived

2029: Quantum-safe required
      └─ No new Ed25519 DIDs for critical systems
      └─ Grace period for migration

2030: Classical deprecated
      └─ Ed25519 DIDs rejected for new issuance
      └─ Existing DIDs supported (read-only)

2032: Classical sunset
      └─ Ed25519 support fully removed
```

## Migration Checklist

### Pre-Migration
- [ ] Inventory all did:key usage
- [ ] Assess quantum risk for each system
- [ ] Calculate required storage/bandwidth increases
- [ ] Budget for migration effort
- [ ] Establish timeline

### Development
- [ ] Install PQC libraries
- [ ] Implement quantum-safe DID generation
- [ ] Implement hybrid mode
- [ ] Update storage schemas
- [ ] Version APIs
- [ ] Create migration scripts
- [ ] Write comprehensive tests

### Testing
- [ ] Unit tests for new algorithms
- [ ] Integration tests
- [ ] Performance benchmarks
- [ ] Security audit
- [ ] User acceptance testing

### Deployment
- [ ] Pilot with internal users
- [ ] Monitor metrics
- [ ] Gradual rollout (10% → 100%)
- [ ] Communicate with users
- [ ] Document changes

### Post-Migration
- [ ] Monitor performance
- [ ] Gather user feedback
- [ ] Optimize as needed
- [ ] Plan for Ed25519 deprecation
- [ ] Schedule periodic reviews

## Common Issues and Solutions

### Issue: DID Too Long for QR Codes

**Problem**: Quantum-safe DIDs (~1800 chars) don't fit in QR codes.

**Solutions**:
1. Use URL shortener: `https://short.link/abc → did:key:zDL...`
2. Use reference: Store DID, encode reference ID
3. Use Falcon-512: Smaller DIDs (~1250 chars)
4. Split QR code: Multiple codes with reassembly

### Issue: Database Field Size

**Problem**: VARCHAR(255) can't hold quantum-safe DIDs.

**Solution**:
```sql
ALTER TABLE dids MODIFY COLUMN did VARCHAR(2000);
-- or
ALTER TABLE dids MODIFY COLUMN did TEXT;
```

### Issue: Performance Degradation

**Problem**: Signing is slower with PQC.

**Solutions**:
1. Cache signatures when possible
2. Use async/background signing
3. Pre-generate key pairs
4. Consider Falcon for better verify performance
5. Scale infrastructure

### Issue: Backward Compatibility

**Problem**: Old clients can't verify new DIDs.

**Solution**:
```python
def verify_with_fallback(did, message, signature):
    try:
        # Try quantum-safe verification
        return verify_pqc(did, message, signature)
    except UnsupportedAlgorithm:
        # Fall back to classical
        return verify_classical(did, message, signature)
    except Exception:
        return False
```

### Issue: User Confusion

**Problem**: Users don't understand why DIDs changed.

**Solution**:
- Clear communication about quantum threat
- Emphasize security benefits
- Provide easy migration tools
- Offer support resources

## Cost Estimation

### Small Deployment (10K users)
- Development: 200 hours × $100/hr = $20,000
- Testing: 100 hours × $100/hr = $10,000
- Infrastructure: +$50/month storage/bandwidth
- **Total**: ~$30,000 + $600/year ongoing

### Medium Deployment (1M users)
- Development: 400 hours × $100/hr = $40,000
- Testing: 200 hours × $100/hr = $20,000
- Infrastructure: +$500/month
- **Total**: ~$60,000 + $6,000/year ongoing

### Large Deployment (100M users)
- Development: 500 hours × $150/hr = $75,000
- Testing: 300 hours × $150/hr = $45,000
- Infrastructure: +$5,000/month
- **Total**: ~$120,000 + $60,000/year ongoing

**ROI**: Cost of migration < 1% of cost of security breach.

## Success Metrics

### Technical Metrics
-  100% of new DIDs use hybrid or PQC
-  < 1% error rate
-  < 200ms latency for DID operations
-  99.9% uptime during migration

### Business Metrics
-  Zero security incidents
-  < 5% user churn during migration
-  Positive user feedback (> 80%)
-  Regulatory compliance maintained

## Resources

- [NIST PQC Standards](https://csrc.nist.gov/projects/post-quantum-cryptography)
- [did:key Specification](https://w3c-ccg.github.io/did-method-key/)
- [Open Quantum Safe](https://openquantumsafe.org/)
- [PQCrypto Library](https://github.com/PQClean/PQClean)
