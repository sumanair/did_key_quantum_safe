# Quantum-Safe DID:Key Implementation

**Making decentralized identifiers (did:key as a simple example) resistant to quantum computer attacks using NIST-approved post-quantum cryptography.**

## Quick Facts

-  **NIST-Approved Algorithms**: Dilithium, SPHINCS+, Falcon (Kyber doesn't apply—it's a KEM for encryption, not a signature algorithm)
-  **Quantum-Resistant**: Protects against attacks from quantum computers
-  **W3C Compatible**: Works with DID Core and Verifiable Credentials specs
-  **Production-Ready**: Comprehensive implementation, tests, and documentation
- ⏰ **Critical Timeline**: Migrate before 2030 for long-lived credentials

## Why Quantum-Safe DIDs?

Current did:key uses Ed25519/ECDSA, which will be broken by quantum computers via Shor's algorithm.

### Recommended Timeline

- **2024-2026**: Add PQC support (work began 2024)
- **2028-2029**: Require PQC for new credentials
- **2030+**: Ed25519 becomes obsolete

Recommendation: adopt Hybrid (e.g., Ed25519 + Dilithium2) or PQC-only immediately for any credentials that need to remain secure beyond 2030, and plan to fully transition to PQC by 2028–2029.

**"Harvest now, decrypt later" attacks**: Adversaries collect encrypted data today to decrypt later with quantum computers. Credentials valid past 2030 need migration **NOW**.

### Why did:key?

- did:key is used here purely for simplicity: no network, no registry, and self-contained keys make it ideal for a minimal, reproducible example.
- The approach generalizes to other DID methods (e.g., did:web, did:ion, did:peer) by publishing PQC verification methods and proofs in their respective resolver/documents.

### Agentic AI Workflows: Why PQC matters even more

- Increased volume and autonomy: AI agents issue, sign, and verify at machine speed—any signature weakness scales the blast radius.
- Long-lived artifacts: Credentials, attestations, and audit trails often exceed 10 years; PQC preserves integrity and non-repudiation across that horizon.
- Machine-to-machine trust: Unattended verification in IoT/edge/robots needs strong signatures to prevent silent large-scale forgeries.
- Harvest-now-decrypt-later: Massive signed datasets created/consumed by agents are vulnerable to future retroactive forgery without PQC.
- Hybrid patterns and multicodec prefixes are algorithm-agnostic; you can swap signature suites as needed.

## Supported Algorithms

This project implements all three NIST-approved signature algorithms applicable to did:key:

| Algorithm | Security | Signature Size | Best For |
|-----------|----------|----------------|----------|
| **Dilithium2**  | NIST Level 2 | 2,420 bytes | General purpose (recommended) |
| **Falcon-512** | NIST Level 1 | 655 bytes | Bandwidth-constrained |
| **SPHINCS+** | NIST Level 1 | 7,856 bytes | Conservative/archival |
| **Hybrid** | Both secure | 2,484 bytes | Transition period (2024-2028) |

Note: Signature sizes reflect our measured `pqcrypto` values and may vary slightly by implementation/parameters. See the measured sizes table below.

**SSI Challenges with Larger Signatures:**
- **Verifiable Credentials**: VCs embed proofs; 2-8 KB signatures significantly increase credential size for storage, transmission, and mobile wallet performance
- **Selective Disclosure**: BBS+ and similar schemes compound size issues when multiple signatures/proofs are needed per credential
- **QR Codes**: Dilithium2 signatures (~2.4 KB) approach or exceed QR capacity; consider Falcon-512 or URL shorteners for physical credential sharing
- **Blockchain Anchoring**: Higher transaction costs and block space for DID operations when signatures are recorded on-chain
- **Mobile Wallets**: Bandwidth and battery drain during signature verification at scale (e.g., conference check-in scanning hundreds of VCs)

**Industry & Research Progress:**

Alongside standardization, there is active industry and research effort focused on making post-quantum cryptography operational at scale. NIST continues to publish deployment and migration guidance, IBM's Quantum Safe initiative provides enterprise-ready tooling and architectural patterns for PQC adoption, and large platforms such as Cloudflare are already running hybrid post-quantum cryptography in production TLS environments. Together, these efforts show that PQC is rapidly transitioning from theory to deployable systems, with practical approaches emerging to manage real-world complexity.

**References:**
- NIST PQC Project: https://csrc.nist.gov/projects/post-quantum-cryptography
- IBM Quantum Safe: https://www.ibm.com/quantum/quantum-safe
- Cloudflare PQC Deployment: https://developers.cloudflare.com/ssl/post-quantum-cryptography/

See [docs/algorithm-comparison.md](docs/algorithm-comparison.md) for detailed comparison.

### Measured Sizes (pqcrypto)

Concrete sizes observed using the `pqcrypto` implementations used in this repo:

| Algorithm | Public Key | Secret Key | Signature |
|-----------|------------|------------|-----------|
| Dilithium2 (ml_dsa_44) | 1,312 B | 2,560 B | 2,420 B |
| Dilithium3 (ml_dsa_65) | 1,952 B | 4,032 B | 3,309 B |
| Falcon-512 | 897 B | 1,281 B | 655 B |
| SPHINCS+-128s | 32 B | 64 B | 7,856 B |

Note: Sizes can vary slightly across libraries/parameter sets; these reflect the exact values from our runtime measurements.

### Note on Kyber (ML-KEM)

- CRYSTALS-Kyber (ML-KEM) is a key encapsulation mechanism for encryption/key agreement, not a signature algorithm.
- The did:key method is signature-based; identifiers embed verification keys used to prove control via signatures.
- Use Kyber in protocols that require encryption (e.g., DIDComm, secure channels), but it does not apply to did:key signatures, hence it is not listed under supported algorithms here.

## Project Structure

```
.
├── README.md                          # You are here
├── docs/
│   ├── getting-started.md            # Installation & quick start
│   ├── implementation.md             # Technical details
│   ├── quantum-threat-analysis.md    # Threat analysis & timeline
│   ├── algorithm-comparison.md       # Detailed algorithm comparison
│   └── migration-guide.md            # Migration strategy
├── specs/
│   └── did-key-quantum-spec.md       # Technical specification
├── src/
│   └── did_key_pqc.py               # Core implementation
├── examples/
│   ├── dilithium2_example.py        # Recommended algorithm
│   ├── falcon512_example.py         # Compact signatures
│   ├── sphincs_example.py           # Conservative hash-based
│   ├── hybrid_example.py            # Ed25519 + Dilithium2
│   └── create_quantum_safe_did.py   # Comprehensive demo
└── tests/
    └── test_did_key_pqc.py          # Test suite
```

## Quick Start

### Installation

```bash
git clone https://github.com/sumanair/did_key_quantum_safe.git
cd did_key_quantum_safe
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

See [docs/getting-started.md](docs/getting-started.md) for detailed installation instructions.

### Run Examples

```bash
# Recommended: Dilithium2
python examples/dilithium2_example.py

# Compact signatures
python examples/falcon512_example.py

# Conservative hash-based
python examples/sphincs_example.py

# Hybrid mode (Ed25519 + Dilithium2)
python examples/hybrid_example.py

# Comprehensive demo
python examples/create_quantum_safe_did.py
```

### Run Tests

```bash
pytest tests/ -v
```

## Documentation

- **[Getting Started](docs/getting-started.md)** - Installation, quick start, first DID
- **[Implementation Guide](docs/implementation.md)** - Key sizes, performance, compatibility
- **[Quantum Threat Analysis](docs/quantum-threat-analysis.md)** - Why quantum-safe DIDs matter
- **[Algorithm Comparison](docs/algorithm-comparison.md)** - Detailed algorithm tradeoffs
- **[Migration Guide](docs/migration-guide.md)** - How to transition your system
- **[Technical Specification](specs/did-key-quantum-spec.md)** - Full technical details

## References

- [DID Method: key](https://w3c-ccg.github.io/did-method-key/)
- [NIST Post-Quantum Cryptography](https://csrc.nist.gov/projects/post-quantum-cryptography)
- [Multicodec Table](https://github.com/multiformats/multicodec/blob/master/table.csv)
- [CRYSTALS-Dilithium](https://pq-crystals.org/dilithium/)
- [FALCON](https://falcon-sign.info/)

## Disclaimer

This is an experimental reference implementation for educational and research purposes. It is provided "as-is" without warranty of any kind. The author makes no guarantees regarding the security, correctness, or suitability of this code for production use. Users are responsible for their own security assessments and should consult cryptographic experts before deploying any post-quantum cryptography in production systems.

## License

MIT
