# Implementation Guide

Technical details about quantum-safe did:key implementation.

## Key Size Comparison

| Algorithm | Public Key | Secret Key | Signature | DID Length |
|-----------|-----------|-----------|-----------|-----------|
| Ed25519 (classical) | 32 B | 32 B | 64 B | ~58 chars |
| Dilithium2 | 1,312 B | 2,528 B | 2,420 B | ~1,800 chars |
| Dilithium3 | 1,952 B | 4,000 B | 3,293 B | ~2,700 chars |
| Falcon-512 | 897 B | 1,281 B | 666 B | ~1,250 chars |
| Falcon-1024 | 1,793 B | 2,305 B | 1,280 B | ~2,500 chars |
| SPHINCS+-128s | 32 B | 64 B | 7,856 B | ~10,550 chars |

**Key observation**: Quantum-safe signatures are **10-120x larger** than Ed25519.

## Performance Characteristics

### Operation Times (Approximate)

| Operation | Ed25519 | Dilithium2 | Falcon-512 | SPHINCS+-128s |
|-----------|---------|-----------|-----------|--------------|
| Key Generation | ~10 μs | ~40 μs | ~12 ms | ~2 ms |
| Signing | ~20 μs | ~70 μs | ~550 μs | ~200 ms |
| Verification | ~40 μs | ~40 μs | ~50 μs | ~200 μs |

**Key observation**: 
- Key generation is **2-10x slower** for lattice-based (Dilithium/Falcon)
- Signing is **3-10000x slower** depending on algorithm
- Verification is **comparable** for most PQC algorithms

## Compatibility

### Platform Support

 **Fully Supported**:
- Python 3.8, 3.9, 3.10, 3.11, 3.12+
- macOS (Intel and Apple Silicon)
- Linux (Ubuntu 20.04+, Debian 11+, RHEL 8+, Alpine)
- Windows 10/11 (x64)

### Backward Compatibility

 **Full Backward Compatibility**:
- Existing Ed25519 DIDs continue to work
- Classical signatures remain verifiable
- No breaking changes to existing systems
- Gradual migration path available

### W3C Compliance

 **W3C DID Core Compliant**:
- DID format matches specification
- DID Document generation supported
- Verification method entries standard

 **Verifiable Credentials Compatible**:
- Works with W3C VC Data Model
- Custom proof suites for each algorithm
- Signature verification integrated

### Known Limitations

 **Size Constraints**:
- DIDs too large for most QR codes (use URL shortener or Falcon-512)
- Database VARCHAR(255) insufficient (need VARCHAR(2000)+)
- API payload size increases

 **Performance Impact**:
- 2-10x slower key generation
- 3-10x slower signing (except SPHINCS+)
- Storage and bandwidth increase 30-120x

## Deprecation Timeline

### Current (2024-2025)

| Algorithm | Status | Recommendation |
|-----------|--------|----------------|
| Ed25519 |  Active | Recommended for now |
| Dilithium2 |  Available | Pilot deployments |
| Falcon-512 |  Available | Constrained environments |
| SPHINCS+ |  Available | Conservative systems |

### 2026-2027: Transition

| Algorithm | Status | Recommendation |
|-----------|--------|----------------|
| Ed25519 |  Discouraged | Limit to < 5 year credentials |
| Dilithium2 |  Default | New deployments |
| Falcon-512 |  Recommended | IoT/constrained |
| SPHINCS+ |  Available | Root keys/archival |

### 2028-2029: Deprecation

| Algorithm | Status | Recommendation |
|-----------|--------|----------------|
| Ed25519 |  Deprecated | P0 systems only |
| Dilithium2 |  Required | All new credentials |
| Falcon-512 |  Recommended | Specific use cases |
| SPHINCS+ |  Available | Regulatory compliance |

### 2030+: End-of-Life

| Algorithm | Status |
|-----------|--------|
| Ed25519 |  Unsupported |
| Dilithium2 |  Required |
| Falcon-512 |  Recommended |
| SPHINCS+ |  Required for archives |

## Storage Requirements

### Per-DID Storage (Bytes)

```
Ed25519:       58 characters ≈ 58 bytes
Dilithium2:  1,800 characters ≈ 1,800 bytes
Falcon-512:  1,250 characters ≈ 1,250 bytes
SPHINCS+:   10,550 characters ≈ 10,550 bytes
```

### Database Schema Changes

**Old (Ed25519)**:
```sql
CREATE TABLE dids (
    id SERIAL PRIMARY KEY,
    did VARCHAR(255),  -- Sufficient
    public_key BYTEA   -- 32 bytes
);
```

**New (Quantum-Safe)**:
```sql
CREATE TABLE dids (
    id SERIAL PRIMARY KEY,
    did VARCHAR(11000),    -- Increased for large DIDs
    algorithm VARCHAR(20), -- 'dilithium2', 'falcon512', etc.
    public_key BYTEA,      -- Up to 2,592 bytes
    signature_sample BYTEA -- For auditing (up to 7,856 bytes)
);
```

### Cost Estimation

Assuming 1 million DIDs:

| Algorithm | Total Size | AWS S3 Monthly |
|-----------|-----------|----------------|
| Ed25519 | 58 MB | $0.003 |
| Dilithium2 | 1.8 GB | $0.08 |
| Falcon-512 | 1.2 GB | $0.05 |
| SPHINCS+ | 10.5 GB | $0.47 |

Manageable for most organizations.

## Bandwidth Considerations

### Average Transmission Size

```
Ed25519 verification:    58 + 64 = 122 bytes
Dilithium2 verification: 1,800 + 2,420 = 4,220 bytes
Falcon-512 verification: 1,250 + 666 = 1,916 bytes
SPHINCS+ verification:   10,550 + 7,856 = 18,406 bytes
```

**Impact**: 
- Dilithium2: ~35x larger than Ed25519
- Falcon-512: ~15x larger
- SPHINCS+: ~150x larger

Plan accordingly for high-volume systems.

## Security Guarantees

### Dilithium2 (NIST Level 2)

**Security equivalent to**: 128-bit symmetric security (e.g., AES-128)

**Known attacks**: None beyond brute force

**Expected security lifetime**: 20+ years

### Falcon-512 (NIST Level 1)

**Security equivalent to**: 128-bit symmetric security

**Known attacks**: Potentially faster lattice attacks being researched

**Expected security lifetime**: 20+ years

### SPHINCS+-128s (NIST Level 1)

**Security equivalent to**: 128-bit symmetric security

**Known attacks**: None (hash-based security well-understood)

**Expected security lifetime**: 30+ years (most conservative)

## Integration Checklist

- [ ] Assess current did:key usage
- [ ] Identify credentials with > 5 year lifetime
- [ ] Plan for Dilithium2 support
- [ ] Update database schemas
- [ ] Implement algorithm detection
- [ ] Add hybrid mode support
- [ ] Test interoperability
- [ ] Train development team
- [ ] Document changes
- [ ] Pilot with select users
- [ ] Monitor performance
- [ ] Gradual production rollout

## See Also

- [quantum-threat-analysis.md](quantum-threat-analysis.md) - Why this matters
- [algorithm-comparison.md](algorithm-comparison.md) - Detailed comparison
- [migration-guide.md](migration-guide.md) - How to migrate

## Measured Sizes (pqcrypto)

Actual sizes observed using `pqcrypto` implementations used in this repo:

- Dilithium2 (ml_dsa_44): public key 1,312 B, secret key 2,560 B, signature 2,420 B
- Dilithium3 (ml_dsa_65): public key 1,952 B, secret key 4,032 B, signature 3,309 B
- Falcon-512: public key 897 B, secret key 1,281 B, signature 655 B
- SPHINCS+-128s: public key 32 B, secret key 64 B, signature 7,856 B

Notes:
- Dilithium sizes can vary slightly across libraries/parameter sets; `pqcrypto` maps Dilithium to modules `ml_dsa_44/65/87` (NIST ML-DSA levels) which yield the sizes above.
- Signature sizes reflect raw signatures from the library APIs; transport or container formats may add bytes.
