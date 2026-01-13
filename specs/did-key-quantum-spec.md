# Quantum-Safe did:key Specification

**Version**: 0.1.0 (Draft)  
**Status**: Experimental  
**Date**: January 9, 2026  
**Author**: Sumabala Nair

## Abstract

This specification extends the did:key method to support post-quantum cryptographic algorithms, ensuring decentralized identifiers remain secure against attacks by quantum computers. It defines new multicodec values, key formats, and implementation guidelines for quantum-resistant did:key identifiers.

## Status of This Document

This is an **indicative reference document** authored individually by an SSI practitioner to illustrate quantum-safe DID patterns. It is not produced by or affiliated with any standards body or working group, rather a personal experimentation on applying NIST post-quantum cryptography to decentralized identifiers. While it follows the format conventions of formal specifications for clarity and accessibility, it reflects a practitioner's exploration of this emerging space.

This document is subject to change. Implementations should be considered experimental until NIST PQC standards are finalized and community consensus on quantum-safe DID approaches emerges.

## 1. Introduction

### 1.1 Background

The did:key method encodes a cryptographic public key directly in the DID string. Current implementations use elliptic curve cryptography (ECC), which is vulnerable to quantum computing attacks via Shor's algorithm. This specification uses did:key as a minimal, self-contained example—patterns and mechanisms here can be applied to other DID methods (e.g., did:web, did:ion, did:peer) by publishing PQC verification methods and proofs in their DID Documents/resolvers.

### 1.2 Goals

1. Enable quantum-safe did:key identifiers
2. Maintain backward compatibility with existing did:key
3. Support hybrid classical+PQC schemes during transition
4. Provide clear migration path
5. Minimize breaking changes to existing infrastructure

### 1.3 Non-Goals

- Replacing all existing did:key identifiers immediately
- Supporting non-NIST-approved PQC algorithms
- Modifying core did:key resolution logic

## 2. Specification

### 2.1 DID Format

Quantum-safe did:key follows the same format as standard did:key:

```
did:key:<multibase-multicodec-public-key>
```

Where:
- `multibase` = base58-btc encoding (starts with 'z')
- `multicodec` = new quantum-safe algorithm identifier
- `public-key` = raw public key bytes

Note on the leading `z`: multibase encodings carry a one-byte prefix to indicate the base used for the payload. The `z` prefix signals base58-btc. Without it, a verifier wouldn't know which alphabet to use to decode the subsequent bytes. This mirrors classical did:key behavior and keeps PQC keys parseable by existing multibase-aware tooling.

Example:
```
did:key:zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8...
         ↑   ↑
         |   Dilithium multicodec prefix (0xd1)
         |
         base58-btc encoding
```

### 2.2 Multicodec Registry

New multicodec values for post-quantum algorithms:

| Algorithm | Multicodec | Hex | Name |
|-----------|------------|-----|------|
| Dilithium2 | `dilithium2-pub` | 0xd102 | ML-DSA-44 public key |
| Dilithium3 | `dilithium3-pub` | 0xd103 | ML-DSA-65 public key |
| Dilithium5 | `dilithium5-pub` | 0xd105 | ML-DSA-87 public key |
| Falcon-512 | `falcon512-pub` | 0xfa512 | Falcon-512 public key |
| Falcon-1024 | `falcon1024-pub` | 0xfa1024 | Falcon-1024 public key |
| SPHINCS+-128s | `sphincs128s-pub` | 0xsp128s | SPHINCS+-SHA2-128s-simple |
| SPHINCS+-128f | `sphincs128f-pub` | 0xsp128f | SPHINCS+-SHA2-128f-simple |
| SPHINCS+-256s | `sphincs256s-pub` | 0xsp256s | SPHINCS+-SHA2-256s-simple |

**Hybrid Multicodec Values**:

| Combination | Multicodec | Hex | Description |
|-------------|------------|-----|-------------|
| Ed25519+Dilithium2 | `ed25519-dilithium2-pub` | 0xed02 | Hybrid classical+PQC |
| Ed25519+Dilithium3 | `ed25519-dilithium3-pub` | 0xed03 | Hybrid classical+PQC |
| P-256+Dilithium2 | `p256-dilithium2-pub` | 0x1202 | Hybrid NIST P-256 + PQC |

### 2.3 Key Format

#### 2.3.1 Pure PQC Format

```
<multicodec-prefix> || <pqc-public-key>
```

Example (Dilithium2):
```
Multicodec: 0xd102 (2 bytes varint-encoded)
Public Key: 1312 bytes (Dilithium2 public key)
Total: 1314 bytes
Encoded: did:key:zDL1...
```

#### 2.3.2 Hybrid Format

```
<multicodec-prefix> || <classical-public-key> || <pqc-public-key>
```

Example (Ed25519+Dilithium2):
```
Multicodec: 0xed02 (2 bytes)
Ed25519 Public Key: 32 bytes
Dilithium2 Public Key: 1312 bytes
Total: 1346 bytes
Encoded: did:key:zED...
```

### 2.4 DID Document Generation

The DID Document is derived from the DID according to standard did:key rules:

```json
{
  "@context": [
    "https://www.w3.org/ns/did/v1",
    "https://w3id.org/security/suites/dilithium-2020/v1"
  ],
  "id": "did:key:zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8",
  "verificationMethod": [{
    "id": "did:key:zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8#zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8",
    "type": "Dilithium2VerificationKey2020",
    "controller": "did:key:zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8",
    "publicKeyMultibase": "zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8"
  }],
  "authentication": [
    "did:key:zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8#zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8"
  ],
  "assertionMethod": [
    "did:key:zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8#zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8"
  ],
  "capabilityDelegation": [
    "did:key:zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8#zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8"
  ],
  "capabilityInvocation": [
    "did:key:zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8#zDL1mAK7HVTjFBpTsjXCGcCnhwm4vB8vW2XKp9vV4QrKZ9pN8"
  ]
}
```

### 2.5 Signature Suites

#### 2.5.1 Dilithium2Signature2020

```json
{
  "type": "Dilithium2Signature2020",
  "created": "2026-01-09T12:00:00Z",
  "verificationMethod": "did:key:zDL1...#zDL1...",
  "proofPurpose": "assertionMethod",
  "proofValue": "z<base58-encoded-dilithium-signature>"
}
```

**Signature Algorithm**:
1. Compute message digest: `H = SHA-512(message)`
2. Sign with Dilithium2: `sig = Dilithium2.Sign(sk, H)`
3. Encode: `proofValue = multibase-encode(sig)`

#### 2.5.2 FalconSignature2020

```json
{
  "type": "FalconSignature2020",
  "created": "2026-01-09T12:00:00Z",
  "verificationMethod": "did:key:zF5...#zF5...",
  "proofPurpose": "assertionMethod",
  "proofValue": "z<base58-encoded-falcon-signature>"
}
```

#### 2.5.3 HybridSignature2020

For hybrid schemes, both signatures are included:

```json
{
  "type": "HybridSignature2020",
  "created": "2026-01-09T12:00:00Z",
  "verificationMethod": "did:key:zED...#zED...",
  "proofPurpose": "assertionMethod",
  "classicalProofValue": "z<base58-ed25519-signature>",
  "quantumSafeProofValue": "z<base58-dilithium-signature>"
}
```

**Verification**: Both signatures MUST verify successfully for the proof to be valid.

## 3. Algorithms

### 3.1 Dilithium (CRYSTALS-Dilithium / ML-DSA)

**Security Levels**:
- Dilithium2: NIST Level 2 (≈ AES-128)
- Dilithium3: NIST Level 3 (≈ AES-192)
- Dilithium5: NIST Level 5 (≈ AES-256)

**Key Sizes**:
```
Dilithium2: Public Key = 1,312 bytes, Signature = 2,420 bytes
Dilithium3: Public Key = 1,952 bytes, Signature = 3,293 bytes
Dilithium5: Public Key = 2,592 bytes, Signature = 4,595 bytes
```

**Performance** (approx., varies by implementation):
```
Key Generation: ~40 μs
Signing: ~70 μs
Verification: ~40 μs
```

**Recommendation**: Use Dilithium2 or Dilithium3 for most applications.

### 3.2 Falcon

**Security Levels**:
- Falcon-512: NIST Level 1 (≈ AES-128)
- Falcon-1024: NIST Level 5 (≈ AES-256)

**Key Sizes**:
```
Falcon-512: Public Key = 897 bytes, Signature = 666 bytes (avg)
Falcon-1024: Public Key = 1,793 bytes, Signature = 1,280 bytes (avg)
```

**Performance**:
```
Key Generation: ~12 ms (slower due to floating-point ops)
Signing: ~550 μs
Verification: ~50 μs
```

**Advantages**: Smaller signatures than Dilithium
**Disadvantages**: More complex implementation, slower key generation

**Recommendation**: Use for constrained environments where signature size matters.

### 3.3 SPHINCS+

**Security Levels**:
- SPHINCS+-128s: NIST Level 1, small signature variant
- SPHINCS+-128f: NIST Level 1, fast variant
- SPHINCS+-256s: NIST Level 3, small signature variant

**Key Sizes**:
```
SPHINCS+-128s: Public Key = 32 bytes, Signature = 7,856 bytes
SPHINCS+-128f: Public Key = 32 bytes, Signature = 17,088 bytes
SPHINCS+-256s: Public Key = 64 bytes, Signature = 29,792 bytes
```

**Performance**:
```
Key Generation: ~2 ms
Signing: 200 ms - 2 seconds (variant dependent)
Verification: 200 μs - 2 ms
```

**Advantages**: 
- Hash-based security (well-understood)
- Tiny public keys
- Conservative fallback option

**Disadvantages**: 
- Very large signatures
- Slow signing

**Recommendation**: Use as conservative backup in critical systems.

## 4. Security Considerations

### 4.1 Algorithm Selection

**High Security (Government, Finance, Medical)**:
- Primary: Dilithium3 or Dilithium5
- Fallback: SPHINCS+-256s
- Consider hybrid with Ed25519

**Standard Security (Most Applications)**:
- Primary: Dilithium2
- Alternative: Falcon-512
- Consider hybrid for transition

**Constrained Devices**:
- Falcon-512 (smaller signatures)
- Consider offloading to more powerful device

### 4.2 Hybrid Schemes

Benefits:
- Security if either algorithm remains secure
- Smooth transition from classical to PQC
- Interoperability during migration

Costs:
- ~2x signature size
- ~2x verification time
- More complex implementation

**Recommendation**: Use hybrid schemes from 2024-2028, then transition to pure PQC.

### 4.3 Key Rotation

**Best Practices**:
1. Rotate keys every 1-2 years
2. Use shorter-lived keys than credential validity
3. Maintain key history for verification
4. Revoke old keys explicitly

### 4.4 Side-Channel Resistance

Implementations MUST use constant-time operations to prevent:
- Timing attacks
- Cache attacks
- Power analysis

Use vetted, audited libraries (e.g., liboqs, pqcrypto).

### 4.5 Random Number Generation

PQC algorithms require high-quality randomness:
- Use cryptographic RNG (CSPRNG)
- Seed from hardware entropy source
- Never reuse randomness

## 5. Implementation Guidelines

### 5.1 Libraries

**Recommended**:
- **liboqs**: Open Quantum Safe project, C library
- **PQClean**: Clean, portable implementations
- **Bouncy Castle**: Java implementations
- **pqcrypto**: Rust implementations

### 5.2 Testing

Required test vectors:
- Key generation deterministic tests
- Signature generation and verification
- Invalid signature rejection
- Cross-implementation compatibility

### 5.3 Interoperability

Implementations MUST:
- Support at least one NIST Level 2+ algorithm
- Follow multicodec registry strictly
- Validate input sizes
- Reject unknown multicodec prefixes gracefully

### 5.4 Migration Path

**Phase 1**: Add support for quantum-safe algorithms
**Phase 2**: Deploy hybrid mode
**Phase 3**: Encourage PQC for new DIDs
**Phase 4**: Deprecate classical-only for long-lived credentials
**Phase 5**: Require PQC

## 6. Examples

### 6.1 Creating a Dilithium2 did:key

```python
from pqcrypto.sign.dilithium2 import generate_keypair
import base58

# Generate key pair
public_key, secret_key = generate_keypair()

# Add multicodec prefix (0xd102)
multicodec_prefix = bytes([0xd1, 0x02])
multicodec_key = multicodec_prefix + public_key

# Encode with base58-btc
encoded = base58.b58encode(multicodec_key).decode('utf-8')

# Create DID
did = f"did:key:z{encoded}"
print(did)
```

### 6.2 Verifying a Dilithium2 Signature

```python
from pqcrypto.sign.dilithium2 import verify
import base58

def verify_did_key_signature(did, message, signature):
    # Remove 'did:key:z' prefix
    encoded_key = did.replace('did:key:z', '')
    
    # Decode base58
    multicodec_key = base58.b58decode(encoded_key)
    
    # Remove multicodec prefix
    public_key = multicodec_key[2:]  # Skip 0xd102
    
    # Verify signature
    try:
        verify(public_key, message, signature)
        return True
    except:
        return False
```

## 7. References

### Normative References

- [DID Core Specification](https://www.w3.org/TR/did-core/)
- [did:key Method Specification](https://w3c-ccg.github.io/did-method-key/)
- [NIST FIPS 203: ML-KEM](https://csrc.nist.gov/pubs/fips/203/final)
- [NIST FIPS 204: ML-DSA](https://csrc.nist.gov/pubs/fips/204/final)
- [NIST FIPS 205: SLH-DSA](https://csrc.nist.gov/pubs/fips/205/final)
- [Multibase Specification](https://datatracker.ietf.org/doc/draft-multiformats-multibase/)
- [Multicodec Specification](https://github.com/multiformats/multicodec)

### Informative References

- [CRYSTALS-Dilithium](https://pq-crystals.org/dilithium/)
- [FALCON](https://falcon-sign.info/)
- [SPHINCS+](https://sphincs.org/)
- [Open Quantum Safe](https://openquantumsafe.org/)

## Appendix A: Multicodec Registration

The following multicodec values are proposed for registration:

```csv
name,tag,code,description
dilithium2-pub,key,0xd102,Dilithium2 public key
dilithium3-pub,key,0xd103,Dilithium3 public key
dilithium5-pub,key,0xd105,Dilithium5 public key
falcon512-pub,key,0xfa512,Falcon-512 public key
falcon1024-pub,key,0xfa1024,Falcon-1024 public key
sphincs128s-pub,key,0xsp128s,SPHINCS+-SHA2-128s-simple public key
ed25519-dilithium2-pub,key,0xed02,Ed25519+Dilithium2 hybrid public key
ed25519-dilithium3-pub,key,0xed03,Ed25519+Dilithium3 hybrid public key
```

## Appendix B: Test Vectors

TODO: Add test vectors once NIST finalizes standards.

## Appendix C: Migration Checklist

- [ ] Identify all did:key usage in systems
- [ ] Assess quantum risk for each use case
- [ ] Select appropriate PQC algorithms
- [ ] Update libraries and dependencies
- [ ] Implement hybrid mode support
- [ ] Test interoperability
- [ ] Deploy to test environment
- [ ] Monitor performance and storage impact
- [ ] Gradual rollout to production
- [ ] Update documentation and training
- [ ] Establish key rotation procedures
- [ ] Plan deprecation of classical algorithms
