# Algorithm Comparison: Classical vs Post-Quantum Cryptography

## Overview

This document provides a detailed comparison of classical cryptographic algorithms currently used in did:key with their post-quantum alternatives.

> Note on examples: We use did:key purely for simplicity and reproducibility—no network, no registry. The patterns here (PQC verification methods, hybrid signing, multicodec prefixes) generalize to other DID methods (e.g., did:web, did:ion, did:peer). See [README: Why did:key?](../README.md#why-didkey) for rationale.


## Quick Comparison Table

| Characteristic | Ed25519 (Classical) | Dilithium2 (PQC) | Falcon-512 (PQC) | SPHINCS+-128s (PQC) |
|----------------|---------------------|------------------|------------------|---------------------|
| **Security Level** | ~128-bit classical | NIST Level 2 | NIST Level 1 | NIST Level 1 |
| **Quantum Secure** |  No |  Yes |  Yes |  Yes |
| **Public Key Size** | 32 bytes | 1,312 bytes | 897 bytes | 32 bytes |
| **Secret Key Size** | 32 bytes | 2,528 bytes | 1,281 bytes | 64 bytes |
| **Signature Size** | 64 bytes | 2,420 bytes | ~666 bytes | 7,856 bytes |
| **Key Gen Speed** | Very Fast (~10 μs) | Fast (~40 μs) | Slow (~12 ms) | Medium (~2 ms) |
| **Sign Speed** | Very Fast (~20 μs) | Fast (~70 μs) | Medium (~550 μs) | Very Slow (~200 ms) |
| **Verify Speed** | Very Fast (~40 μs) | Fast (~40 μs) | Fast (~50 μs) | Fast (~200 μs) |
| **DID Length** | ~58 chars | ~1,800 chars | ~1,250 chars | ~10,550 chars |
| **Maturity** | Mature (10+ years) | Standardized (2024) | Standardized (2024) | Standardized (2024) |
| **Complexity** | Low | Medium | High | Medium |
| **Hardware Support** | Yes | Limited | No | Limited |

### Note on Kyber (ML-KEM)

Kyber is a KEM for encryption/key agreement and not a signature algorithm. did:key is signature-based, so Kyber is out of scope for the identifier and is not included in this comparison. Kyber can be used alongside did:key in protocols that require encryption (e.g., DIDComm).

## Detailed Algorithm Analysis

### Ed25519 (Current Standard)

**Type**: Elliptic Curve Digital Signature Algorithm (EdDSA)  
**Curve**: Curve25519  
**Status**:  Quantum-vulnerable

#### Strengths
- Extremely fast performance
- Tiny keys and signatures
- Widely deployed and tested
- Hardware acceleration available
- Simple implementation
- Strong classical security

#### Weaknesses
- **Vulnerable to Shor's algorithm**
- Will become insecure with quantum computers
- No quantum-safe migration path without breaking changes

#### Use Cases (Until Quantum Threat)
-  Short-lived sessions
-  Real-time authentication
-  Mobile applications
-  IoT devices
-  Long-term credentials
-  Legally binding documents

#### Recommended Phase-Out Timeline
- **2026**: Start adding quantum-safe alternatives
- **2028**: Deprecate for new long-lived credentials
- **2030**: Require migration for critical systems
- **2032**: Full deprecation

---

### CRYSTALS-Dilithium (Recommended PQC)

**Type**: Lattice-based digital signature  
**Variants**: Dilithium2, Dilithium3, Dilithium5  
**NIST Name**: ML-DSA (Module-Lattice-Based Digital Signature Algorithm)  
**Status**:  NIST Standard (2024)

#### Dilithium2 (Most Common)

**Security**: NIST Level 2 (≈ AES-128, ≈ SHA-256)

**Key Sizes**:
```
Public Key:  1,312 bytes (41x larger than Ed25519)
Secret Key:  2,528 bytes (79x larger)
Signature:   2,420 bytes (38x larger)
```

**Performance** (Intel i7, reference implementation):
```
Key Generation:  ~40 μs   (4x slower than Ed25519)
Signing:         ~70 μs   (3.5x slower)
Verification:    ~40 μs   (comparable)
```

#### Strengths
-  **Quantum-resistant** based on lattice problems
-  Fast signing and verification
-  NIST-approved standard
-  Conservative security assumptions
-  Good performance/size tradeoff
-  Multiple implementations available
-  Suitable for general-purpose use

#### Weaknesses
-  Much larger keys and signatures
-  Higher bandwidth requirements
-  More complex implementation
-  Limited hardware acceleration
-  Newer (less battle-tested)

#### Comparison with Dilithium3 and Dilithium5

| Metric | Dilithium2 | Dilithium3 | Dilithium5 |
|--------|-----------|-----------|-----------|
| Security | NIST Level 2 | NIST Level 3 | NIST Level 5 |
| Equivalent | AES-128 | AES-192 | AES-256 |
| Public Key | 1,312 B | 1,952 B | 2,592 B |
| Signature | 2,420 B | 3,293 B | 4,595 B |
| Speed | Fastest | Medium | Slower |
| Use Case | Standard | High Security | Top Secret |

#### Recommendation
- **Dilithium2**: Default choice for most applications
- **Dilithium3**: Government/financial with high security requirements
- **Dilithium5**: Military/intelligence agencies, top-secret data

#### Use Cases
-  Long-term credentials (10+ years)
-  Legal documents
-  Financial records
-  Medical records
-  Enterprise PKI
-  Government identity
-  Constrained IoT (consider Falcon)
-  QR codes (too large)

---

### FALCON (Compact Alternative)

**Type**: Lattice-based digital signature  
**Variants**: Falcon-512, Falcon-1024  
**Status**:  NIST Standard (2024)

#### Falcon-512

**Security**: NIST Level 1 (≈ AES-128)

**Key Sizes**:
```
Public Key:  897 bytes  (28x larger than Ed25519)
Secret Key:  1,281 bytes
Signature:   ~666 bytes (10x larger, but 3.6x smaller than Dilithium2)
```

**Performance**:
```
Key Generation:  ~12 ms   (1200x slower than Ed25519!)
Signing:         ~550 μs  (27x slower)
Verification:    ~50 μs   (comparable)
```

#### Strengths
-  **Smallest signatures** among NIST PQC algorithms
-  Fast verification
-  Good for constrained environments
-  Quantum-resistant
-  Strong security proofs

#### Weaknesses
-  **Very slow key generation** (floating-point arithmetic)
-  Complex implementation (harder to make constant-time)
-  More vulnerable to side-channel attacks
-  Higher implementation risk
-  Still 10x larger than classical

#### Comparison: Falcon-512 vs Falcon-1024

| Metric | Falcon-512 | Falcon-1024 |
|--------|-----------|------------|
| Security | NIST Level 1 | NIST Level 5 |
| Public Key | 897 B | 1,793 B |
| Signature | ~666 B | ~1,280 B |
| Key Gen | ~12 ms | ~24 ms |

#### Recommendation
Use Falcon when:
- Signature size is critical bottleneck
- Bandwidth is extremely limited
- Keys are generated infrequently
- You have expertise in side-channel protection

Avoid Falcon if:
- Keys are generated frequently
- You need simpler implementation
- Development resources are limited

#### Use Cases
-  Bandwidth-constrained systems
-  Pre-generated key pairs
-  Satellite communications
-  Certificate chains (smaller overhead)
-  Frequent key rotation (slow keygen)
-  IoT with dynamic keys

---

### SPHINCS+ (Conservative Backup)

**Type**: Stateless hash-based signature  
**Variants**: Multiple (by size/speed tradeoff)  
**NIST Name**: SLH-DSA (Stateless Hash-Based Digital Signature Algorithm)  
**Status**:  NIST Standard (2024)

#### SPHINCS+-SHA2-128s-simple

**Security**: NIST Level 1, conservative

**Key Sizes**:
```
Public Key:  32 bytes   (same as Ed25519!)
Secret Key:  64 bytes
Signature:   7,856 bytes (123x larger than Ed25519)
```

**Performance**:
```
Key Generation:  ~2 ms
Signing:         ~200 ms  (10,000x slower!)
Verification:    ~200 μs
```

#### Strengths
-  **Tiny public keys** (same as Ed25519)
-  **Most conservative security** (hash-based)
-  Well-understood security foundations
-  No complex math (just hashing)
-  Easier to implement correctly
-  Good verification speed

#### Weaknesses
-  **Extremely large signatures** (7.8 KB to 29 KB)
-  **Very slow signing** (200 ms to 2 seconds)
-  Impractical for many use cases
-  High bandwidth consumption

#### SPHINCS+ Variants

| Variant | Signature Size | Sign Time | Use Case |
|---------|---------------|-----------|----------|
| SPHINCS+-128s | 7,856 B | ~200 ms | Smallest signature |
| SPHINCS+-128f | 17,088 B | ~50 ms | Faster signing |
| SPHINCS+-256s | 29,792 B | ~2 sec | Higher security |

#### Recommendation
Use SPHINCS+ as:
- Conservative fallback option
- When hash-based security is required
- Long-term archival signatures (sign once, verify many)
- Regulatory compliance requiring hash-based crypto

Avoid SPHINCS+ for:
- Real-time systems
- Frequent signing operations
- Bandwidth-limited environments
- Mobile applications

#### Use Cases
-  Root CA certificates (sign rarely, verify often)
-  Firmware signing (one-time operation)
-  Long-term archival (decades)
-  Regulatory compliance
-  User authentication
-  Real-time protocols
-  IoT devices

---

## Hybrid Schemes

### Ed25519 + Dilithium2

**Concept**: Sign with both algorithms, verify both signatures.

**Security**: System remains secure if **either** algorithm is secure.

**Sizes**:
```
Public Keys:  32 + 1,312 = 1,344 bytes
Signatures:   64 + 2,420 = 2,484 bytes
```

**Performance**:
```
Signing:      2x slower (both operations)
Verification: 2x slower (both must succeed)
```

#### Advantages
-  Defense-in-depth security
-  Smooth migration path
-  Backward compatibility possible
-  Insurance against algorithm breaks

#### Disadvantages
-  Doubled signature size
-  Doubled computation
-  More complex implementation
-  Two points of failure

#### Recommendation
Use hybrid during **transition period (2024-2028)**:
- Start of quantum-safe migration
- When backward compatibility is needed
- High-security environments
- Gradual ecosystem transition

Switch to pure PQC by **2028-2030**:
- When PQC is mature and trusted
- Quantum threat becomes more imminent
- Ecosystem fully supports PQC

#### Algorithm-Agnostic Hybrid

Hybrid is a pattern, not a fixed pair. You can combine any two independent signature suites (e.g., P-256 + Dilithium3, Ed25519 + Falcon-512, SPHINCS+-128s + Dilithium2).

- Requirements: advertise both verification methods in the DID Document, define multicodec prefixes for both key types, and ensure your proof format can carry two signatures.
- Verification policy: choose whether verifiers must require both signatures or accept either one (document this explicitly for interop).

---

## Selection Guide

### Decision Tree

```
Do you need quantum resistance?
├─ No (short-lived, < 5 years)
│  └─ Use Ed25519
│
└─ Yes (long-lived, > 5 years)
   │
   ├─ Is signature size critical?
   │  ├─ Yes (< 1 KB)
   │  │  └─ Use Falcon-512
   │  └─ No
   │     └─ Continue...
   │
   ├─ Is signing speed critical?
   │  ├─ Yes (< 1 ms)
   │  │  └─ Use Dilithium2
   │  └─ No
   │     └─ Continue...
   │
   ├─ Need maximum security?
   │  ├─ Yes (government/military)
   │  │  └─ Use Dilithium5 or SPHINCS+
   │  └─ No
   │     └─ Use Dilithium2 or Dilithium3
   │
   └─ Transition period (2024-2028)?
      └─ Use Hybrid (Ed25519 + Dilithium)
```

### By Use Case

| Use Case | Recommended | Alternative | Avoid |
|----------|------------|-------------|-------|
| Standard Authentication | Dilithium2 | Hybrid | SPHINCS+ |
| Long-term Credentials | Dilithium3 | Dilithium2 | Ed25519 |
| Legal Documents | Dilithium3 | SPHINCS+ | Ed25519 |
| Medical Records | Dilithium3 | Dilithium5 | Falcon |
| Financial Records | Dilithium3 | Hybrid | Ed25519 |
| IoT Devices | Falcon-512 | Dilithium2 | SPHINCS+ |
| Mobile Apps | Dilithium2 | Falcon-512 | SPHINCS+ |
| Firmware Signing | SPHINCS+ | Dilithium5 | Ed25519 |
| Root Certificates | SPHINCS+ | Dilithium5 | Ed25519 |
| Session Keys | Ed25519* | Dilithium2 | SPHINCS+ |
| QR Codes | Ed25519* | Falcon-512† | Dilithium |

\* Ed25519 acceptable for short-lived  
† Falcon-512 if quantum-safe required

### By Environment

| Environment | Constraint | Recommendation |
|-------------|-----------|----------------|
| Data Center | None | Dilithium3 |
| Edge Server | Bandwidth | Dilithium2 |
| Desktop App | None | Dilithium2 |
| Mobile App | Battery | Dilithium2 |
| IoT Device | Memory | Falcon-512 |
| Embedded | CPU | Falcon-512 or precomputed |
| Satellite | Bandwidth | Falcon-512 |
| Constrained IoT | All | Consider Ed25519 short-term |

## Migration Strategy

### Timeline

```
2024-2025: Standardization & Development
├─ Implement PQC libraries
├─ Add hybrid support
└─ Test interoperability

2026-2027: Gradual Adoption
├─ Deploy hybrid mode
├─ Offer PQC for new DIDs
└─ Maintain backward compatibility

2028-2029: Accelerated Migration
├─ Encourage pure PQC
├─ Deprecate Ed25519 for long-lived
└─ Require PQC for government

2030+: Pure PQC
├─ Mandate PQC for new credentials
├─ Revoke old Ed25519 keys
└─ Quantum threat likely imminent
```

### Migration Approach

**Phase 1: Add PQC Support (2024-2025)**
- Implement Dilithium2 and Falcon-512
- Test with pilot users
- Maintain 100% Ed25519 compatibility

**Phase 2: Hybrid Mode (2026-2027)**
- Default to Ed25519+Dilithium2 hybrid
- Allow pure PQC opt-in
- Train developers and users

**Phase 3: PQC Default (2028-2029)**
- Default new DIDs to pure Dilithium2
- Warn about Ed25519 deprecation
- Provide migration tools

**Phase 4: PQC Mandatory (2030+)**
- Require PQC for long-lived credentials
- Sunset Ed25519 for new issuance
- Provide grace period for migration

## Cost Analysis

### Storage Costs

Assuming 1 million DIDs with signatures:

| Algorithm | DID Size | Sig Size | Total Storage | Cost (AWS S3) |
|-----------|----------|----------|---------------|---------------|
| Ed25519 | 58 B | 64 B | 122 MB | $0.003/month |
| Dilithium2 | 1.8 KB | 2.4 KB | 4.2 GB | $0.10/month |
| Falcon-512 | 1.2 KB | 666 B | 1.9 GB | $0.04/month |
| SPHINCS+ | 10.5 KB | 7.9 KB | 18.4 GB | $0.42/month |

**Conclusion**: Storage costs increase 30-150x but remain affordable.

### Bandwidth Costs

Assuming 1 billion verifications/month:

| Algorithm | Bytes Transferred | Cost (AWS) |
|-----------|------------------|-----------|
| Ed25519 | 122 GB | $10.98 |
| Dilithium2 | 4.2 TB | $378 |
| Falcon-512 | 1.9 TB | $171 |
| SPHINCS+ | 18.4 TB | $1,656 |

**Conclusion**: Bandwidth costs increase significantly but manageable for most.

### Compute Costs

Generally negligible compared to storage/bandwidth.

PQC adds ~0.1ms per operation, minimal CPU cost increase.

## Recommendations Summary

### For Most Applications
**Use Dilithium2**
- Good balance of security, performance, and size
- NIST-approved standard
- Suitable for general-purpose use

### For Constrained Environments
**Use Falcon-512**
- Smaller signatures than Dilithium
- Pre-generate keys to avoid slow keygen
- Test carefully for side-channel resistance

### For Critical Infrastructure
**Use Dilithium3 or Dilithium5**
- Higher security margins
- Suitable for government/military
- Regulatory compliance

### For Conservative Backup
**Use SPHINCS+ for root keys**
- Most conservative security
- Sign rarely, verify often
- Archival purposes

### For Transition Period
**Use Hybrid Ed25519+Dilithium2**
- During 2024-2028
- Gradual ecosystem migration
- Backward compatibility

## References

1. NIST Post-Quantum Cryptography Standardization
2. "CRYSTALS-Dilithium: A Lattice-Based Digital Signature Scheme"
3. "Fast-Fourier Lattice-based Compact Signatures over NTRU" (FALCON)
4. "SPHINCS+: Stateless Hash-Based Signatures"
5. Benchmark data: PQClean, liboqs, Open Quantum Safe
