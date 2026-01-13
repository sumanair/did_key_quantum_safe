# Quantum Threat Analysis for did:key

## Executive Summary

Current did:key implementations rely on classical public-key cryptography (primarily elliptic curve cryptography) that will be vulnerable to attacks by sufficiently powerful quantum computers. This document analyzes the specific threats and provides recommendations for quantum-safe alternatives.

## Current did:key Cryptographic Landscape

### Common Key Types in did:key

1. **Ed25519 (EdDSA)** - `multicodec: 0xed (237)`
   - Curve25519-based signature scheme
   - 32-byte public keys, 64-byte signatures
   - Most commonly used in did:key implementations

2. **secp256k1** - `multicodec: 0xe7 (231)`
   - Bitcoin/Ethereum curve
   - Used in blockchain-based identity systems

3. **P-256 (NIST)** - `multicodec: 0x1200`
   - NIST standardized curve
   - Used in enterprise systems

4. **P-384** - `multicodec: 0x1201`
   - Higher security level NIST curve

5. **RSA** - `multicodec: 0x1205 (4613)`
   - 2048-bit or higher
   - Less common in modern did:key

## Quantum Computing Threat Model
### Agentic AI and SSI

As agentic AI adoption increases, SSI workflows shift to high-throughput, autonomous signing and verification:

- Scale and velocity: Agents operate at machine speed; any ability to forge classical signatures multiplies quickly across automated pipelines.
- Longevity: Credentials, provenance chains, and audit logs often outlive 10+ years; PQC is necessary to keep these artifacts defensible beyond quantum timelines.
- M2M trust: IoT and service agents verify unattended; PQC reduces risk of undetected mass forgery in machine-only loops.
- HNDL at AI scale: “Harvest-now, decrypt-later” becomes “harvest-now, forge-later” for signatures; PQC signatures prevent retroactive invalidation.

Recommendation: Prefer PQC (e.g., Dilithium2) for agent workflows now; use Hybrid (Ed25519 + Dilithium2) during 2024–2028 where ecosystems still require classical support.

### Shor's Algorithm

**Impact**: Breaks integer factorization and discrete logarithm problems in polynomial time.

**Affects**:
- All RSA variants
- All elliptic curve cryptography (ECC)
  - ECDSA (Elliptic Curve Digital Signature Algorithm)
  - EdDSA (Edwards-curve Digital Signature Algorithm)
  - ECDH (Elliptic Curve Diffie-Hellman)

**Quantum Resources Required**:
```
Breaking RSA-2048: ~20 million noisy qubits or ~4,000 logical qubits
Breaking ECC-256: ~2,330 logical qubits
Breaking Curve25519: ~2,200 logical qubits
```

**Timeline Estimates**:
- **Optimistic (for security)**: 2040+
- **Realistic**: 2030-2035
- **Pessimistic (for security)**: 2028-2030

### Grover's Algorithm

**Impact**: Quadratic speedup for search problems, reducing symmetric key security by half.

**Affects**:
- SHA-256 → effectively 128-bit security
- AES-128 → effectively 64-bit security
- AES-256 → effectively 128-bit security

**Mitigation**: Double key sizes for symmetric cryptography (use AES-256 instead of AES-128).

## Specific Vulnerabilities in did:key

### 1. Key Compromise

**Scenario**: Attacker obtains a did:key DID string containing a public key.

**Classical Security**: Cannot derive private key from public key.

**Quantum Threat**: 
- Quantum computer can compute private key from public key
- All signatures created with that key can be forged
- All messages encrypted to that key can be decrypted

**Impact on DIDs**:
```
did:key:z6MkhaXgBZDvotDkL5257faiztiGiC2QtKLGpbnnEGta2doK
         ↑
         This Ed25519 public key can be broken
```

### 2. Retroactive Attacks ("Harvest Now, Decrypt Later")

**Scenario**: Adversary collects encrypted/signed data today to attack later.

**Threat Timeline**:
```
2024                    2030                    2035
 |                       |                       |
 +----- Safe Period -----+--- Danger Zone ------+
 |                       |                       |
 |                       |                       |
Store encrypted data    Quantum computer        All historical data
signed with did:key     becomes available       can be decrypted
```

**Critical Use Cases**:
- Long-lived credentials (10+ years)
- Medical records
- Financial records
- Legal documents
- Government documents

### 3. Verifiable Credential Vulnerability

**Scenario**: Verifiable Credentials (VCs) signed with quantum-vulnerable keys.

```json
{
  "@context": [...],
  "type": ["VerifiableCredential"],
  "issuer": "did:key:z6Mk...",  ← Quantum-vulnerable
  "issuanceDate": "2024-01-09",
  "credentialSubject": { ... },
  "proof": {
    "type": "Ed25519Signature2020",  ← Will be forgeable
    "created": "2024-01-09T12:00:00Z",
    "verificationMethod": "did:key:z6Mk...#z6Mk...",
    "proofValue": "z5D..."  ← Forged by quantum attacker
  }
}
```

**Impact**:
- Historical VCs can be forged retroactively
- Trust in credential ecosystems collapses
- Non-repudiation properties lost

### 4. DID Document Manipulation

**Scenario**: DID documents updated with quantum-vulnerable signatures.

**Attack**:
1. Attacker breaks the controller's private key
2. Creates fraudulent DID document updates
3. Claims they were created during the valid period

### 5. Transaction Malleability

For blockchain-anchored DIDs that reference did:key:
- Quantum attacker can forge transaction signatures
- Rewrite history of DID operations
- Steal funds or identities

## Risk Assessment Matrix

| Use Case | Sensitivity | Lifetime | Quantum Risk | Priority |
|----------|-------------|----------|--------------|----------|
| Ephemeral sessions | Low | Minutes-Days | Low | P3 |
| Standard authentication | Medium | Days-Months | Medium | P2 |
| Verifiable credentials | High | Years | **Critical** | **P0** |
| Legal documents | High | Decades | **Critical** | **P0** |
| Medical records | High | Lifetime | **Critical** | **P0** |
| Financial records | High | 7+ years | **Critical** | **P0** |
| IoT device identity | Medium | 5-10 years | High | P1 |
| Government IDs | High | 10+ years | **Critical** | **P0** |

## Recommended Timeline

### Phase 1: Standardization (2024-2025)
- Define quantum-safe did:key specifications
- Register new multicodec values
- Create implementation guidelines

### Phase 2: Implementation (2025-2026)
- Develop libraries and tooling
- Create hybrid classical+PQC solutions
- Test interoperability

### Phase 3: Migration (2026-2028)
- Deploy quantum-safe options
- Encourage hybrid mode adoption
- Maintain backward compatibility

### Phase 4: Mandatory Transition (2028-2030)
- Deprecate quantum-vulnerable algorithms for high-security use cases
- Require PQC for long-lived credentials
- Full ecosystem support

### Phase 5: Quantum-Only (2030+)
- Phase out classical algorithms
- Pure PQC deployments
- Assumes quantum threat is imminent

## Mitigation Strategies

### Strategy 1: Quantum-Safe Algorithms

Replace vulnerable algorithms with NIST-approved PQC:

```
did:key:z<dilithium-public-key>
did:key:z<falcon-public-key>
did:key:z<sphincs-public-key>
```

### Strategy 2: Hybrid Approach

Combine classical and PQC for defense-in-depth:

```
did:key:z<ed25519+dilithium-combined-key>
```

Security: System remains secure if **either** algorithm is secure.

### Strategy 3: Cryptographic Agility

Build systems that can:
- Support multiple algorithms simultaneously
- Migrate gracefully between algorithms
- Update without breaking existing integrations

### Strategy 4: Algorithm Versioning

Embed algorithm version and expiry in the DID:

```
did:key:v2:z<pqc-key>:exp:2030
```

### Strategy 5: Key Rotation Protocols

Implement automated key rotation:
- Rotate keys before quantum threat materializes
- Maintain audit trail of rotations
- Revoke old quantum-vulnerable keys

## Cost-Benefit Analysis

### Costs of Migration

1. **Larger Keys/Signatures**
   - Storage: 30-60x increase
   - Bandwidth: Similar increase
   - Impact: Higher cloud storage costs, slower mobile performance

2. **Implementation Complexity**
   - New libraries required
   - Testing and validation
   - Developer training

3. **Performance**
   - Key generation: 2-10x slower
   - Signing: 1-5x slower
   - Verification: Comparable or faster

4. **Ecosystem Disruption**
   - Breaking changes to APIs
   - Compatibility layers needed
   - User confusion

### Benefits of Migration

1. **Long-term Security**
   - Protection against quantum attacks
   - Future-proof identity infrastructure

2. **Regulatory Compliance**
   - NIST guidance compliance
   - Government requirements (likely by 2028)

3. **Trust Preservation**
   - Maintain non-repudiation
   - Preserve credential value

4. **First-Mover Advantage**
   - Market differentiation
   - Establish standards leadership

### Break-Even Analysis

**Cost of Migration**: $500K - $5M (for large system)
**Cost of Quantum Breach**: $100M+ (credentials compromised, legal liability, reputation damage)

**ROI**: Infinite (prevents catastrophic failure)

## Conclusion

The quantum threat to did:key is **real and approaching**. Organizations using did:key for high-value, long-lived credentials should:

1. **Immediately**: Begin planning quantum-safe migration
2. **2024-2025**: Pilot quantum-safe implementations
3. **2026-2028**: Deploy hybrid solutions
4. **By 2030**: Complete migration for critical systems

**Recommendation**: Treat this as a **P0 security initiative** for any system with credentials lasting beyond 2030.

## References

1. NIST IR 8413: "Status Report on the Third Round of the NIST PQC Standardization Process"
2. ETSI GR QSC 001: "Quantum-Safe Cryptography (QSC); Quantum-safe algorithmic framework"
3. NSA CNSS Advisory Memorandum: "Quantum Computing and Post-Quantum Cryptography"
4. Mosca's Theorem on Quantum Risk: x + y > z (where x=migration time, y=shelf life, z=time until quantum threat)
