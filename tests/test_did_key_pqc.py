"""
Test suite for quantum-safe DID:key implementation.

Run with: pytest test_did_key_pqc.py -v
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.did_key_pqc import (
    QuantumSafeDIDKey,
    HybridDIDKey,
    PQCAlgorithm,
    MulticodecPrefix
)


class TestQuantumSafeDIDKey:
    """Test quantum-safe DID:key creation and operations."""

    def test_dilithium2_key_generation(self):
        """Test Dilithium2 key pair generation."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        public_key, secret_key = did_key.generate_keypair()

        assert public_key is not None
        assert secret_key is not None
        assert len(public_key) == 1312  # Dilithium2 public key size
        assert len(secret_key) == 2560  # Dilithium2 secret key size (ml_dsa_44)

    def test_dilithium3_key_generation(self):
        """Test Dilithium3 key pair generation."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM3)
        public_key, secret_key = did_key.generate_keypair()

        assert len(public_key) == 1952  # Dilithium3 public key size
        assert len(secret_key) == 4032  # Dilithium3 secret key size (ml_dsa_65)

    def test_falcon512_key_generation(self):
        """Test Falcon-512 key pair generation."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.FALCON512)
        public_key, secret_key = did_key.generate_keypair()

        assert len(public_key) == 897  # Falcon-512 public key size
        assert len(secret_key) == 1281  # Falcon-512 secret key size

    def test_did_creation(self):
        """Test DID string creation."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()
        did = did_key.create_did()

        assert did.startswith('did:key:z')
        assert len(did) > 20
        assert ' ' not in did
        assert '\n' not in did

    def test_did_uniqueness(self):
        """Test that different key pairs produce different DIDs."""
        did_key1 = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key1.generate_keypair()
        did1 = did_key1.create_did()

        did_key2 = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key2.generate_keypair()
        did2 = did_key2.create_did()

        assert did1 != did2

    def test_signature_creation(self):
        """Test message signing."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()

        message = b"Test message for signing"
        signature = did_key.sign(message)

        assert signature is not None
        assert len(signature) > 0
        # Dilithium2 signatures are ~2420 bytes
        assert 2000 < len(signature) < 3000

    def test_signature_verification_valid(self):
        """Test verification of valid signature."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()
        did = did_key.create_did()

        message = b"Valid message"
        signature = did_key.sign(message)

        is_valid = QuantumSafeDIDKey.verify(did, message, signature)
        assert is_valid is True

    def test_signature_verification_invalid_message(self):
        """Test that verification fails with wrong message."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()
        did = did_key.create_did()

        original_message = b"Original message"
        signature = did_key.sign(original_message)

        tampered_message = b"Tampered message"
        is_valid = QuantumSafeDIDKey.verify(did, tampered_message, signature)
        assert is_valid is False

    def test_signature_verification_invalid_signature(self):
        """Test that verification fails with corrupted signature."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()
        did = did_key.create_did()

        message = b"Test message"
        signature = did_key.sign(message)

        # Corrupt the signature
        corrupted_sig = bytes([b ^ 0xFF for b in signature[:10]]) + signature[10:]

        is_valid = QuantumSafeDIDKey.verify(did, message, corrupted_sig)
        assert is_valid is False

    def test_did_document_generation(self):
        """Test DID Document generation."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()
        did_key.create_did()

        did_doc = did_key.to_did_document()

        assert '@context' in did_doc
        assert 'id' in did_doc
        assert 'verificationMethod' in did_doc
        assert 'authentication' in did_doc
        assert 'assertionMethod' in did_doc

        assert did_doc['id'] == did_key.did
        assert len(did_doc['verificationMethod']) == 1
        assert did_doc['verificationMethod'][0]['type'] == 'Dilithium2VerificationKey2020'

    def test_multicodec_prefix_dilithium2(self):
        """Test correct multicodec prefix for Dilithium2."""
        prefix = MulticodecPrefix.get_prefix(PQCAlgorithm.DILITHIUM2)
        assert prefix == bytes([0xd1, 0x02])

    def test_multicodec_prefix_falcon512(self):
        """Test correct multicodec prefix for Falcon-512."""
        prefix = MulticodecPrefix.get_prefix(PQCAlgorithm.FALCON512)
        assert prefix == bytes([0xfa, 0x51, 0x12])

    def test_key_sizes_retrieval(self):
        """Test getting key size information."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        sizes = did_key.get_key_sizes()

        assert 'public_key' in sizes
        assert 'secret_key' in sizes
        assert 'signature' in sizes
        assert sizes['public_key'] == 1312
        assert sizes['signature'] == 2420

    def test_sign_without_keypair(self):
        """Test that signing fails without generating keys first."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)

        with pytest.raises(ValueError):
            did_key.sign(b"message")

    def test_create_did_without_keypair(self):
        """Test that DID creation fails without generating keys first."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)

        with pytest.raises(ValueError):
            did_key.create_did()


class TestHybridDIDKey:
    """Test hybrid classical+PQC DID:key."""

    def test_hybrid_key_generation(self):
        """Test hybrid key pair generation."""
        hybrid = HybridDIDKey(pqc_algorithm=PQCAlgorithm.DILITHIUM2)
        (ed_pub, ed_sec), (pqc_pub, pqc_sec) = hybrid.generate_keypair()

        assert len(ed_pub) == 32  # Ed25519 public key
        assert len(ed_sec) == 32  # Ed25519 secret key
        assert len(pqc_pub) == 1312  # Dilithium2 public key
        assert len(pqc_sec) == 2560  # Dilithium2 secret key (ml_dsa_44)

    def test_hybrid_did_creation(self):
        """Test hybrid DID creation."""
        hybrid = HybridDIDKey(pqc_algorithm=PQCAlgorithm.DILITHIUM2)
        hybrid.generate_keypair()
        did = hybrid.create_did()

        assert did.startswith('did:key:z')
        # Hybrid DIDs are longer due to two public keys
        assert len(did) > 1000

    def test_hybrid_signing(self):
        """Test signing with both algorithms."""
        hybrid = HybridDIDKey(pqc_algorithm=PQCAlgorithm.DILITHIUM2)
        hybrid.generate_keypair()

        message = b"Hybrid signature test"
        ed_sig, pqc_sig = hybrid.sign(message)

        assert len(ed_sig) == 64  # Ed25519 signature size
        assert 2000 < len(pqc_sig) < 3000  # Dilithium2 signature size

    def test_hybrid_with_dilithium3(self):
        """Test hybrid with Dilithium3."""
        hybrid = HybridDIDKey(pqc_algorithm=PQCAlgorithm.DILITHIUM3)
        (ed_pub, _), (pqc_pub, _) = hybrid.generate_keypair()

        assert len(ed_pub) == 32
        assert len(pqc_pub) == 1952  # Dilithium3 public key


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_empty_message_signing(self):
        """Test signing an empty message."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()

        signature = did_key.sign(b"")
        assert signature is not None
        assert len(signature) > 0

    def test_large_message_signing(self):
        """Test signing a large message."""
        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()

        large_message = b"x" * 1000000  # 1MB message
        signature = did_key.sign(large_message)
        assert signature is not None

    def test_invalid_did_format(self):
        """Test verification with invalid DID format."""
        message = b"test"
        signature = b"fake_signature"

        is_valid = QuantumSafeDIDKey.verify("invalid:did", message, signature)
        assert is_valid is False

    def test_verify_with_short_multicodec(self):
        """Test verification with malformed multicodec."""
        is_valid = QuantumSafeDIDKey.verify("did:key:zX", b"msg", b"sig")
        assert is_valid is False


class TestAlgorithmComparison:
    """Test different algorithms for compatibility and correctness."""

    @pytest.mark.parametrize("algorithm", [
        PQCAlgorithm.DILITHIUM2,
        PQCAlgorithm.DILITHIUM3,
        PQCAlgorithm.FALCON512,
    ])
    def test_algorithm_round_trip(self, algorithm):
        """Test complete round trip for each algorithm."""
        did_key = QuantumSafeDIDKey(algorithm=algorithm)
        did_key.generate_keypair()
        did = did_key.create_did()

        message = b"Round trip test"
        signature = did_key.sign(message)

        is_valid = QuantumSafeDIDKey.verify(did, message, signature)
        assert is_valid is True

    def test_cross_algorithm_verification_fails(self):
        """Test that signatures from one algorithm don't verify with another."""
        # Create DID with Dilithium2
        did_key1 = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key1.generate_keypair()
        did1 = did_key1.create_did()

        # Create DID with Dilithium3
        did_key2 = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM3)
        did_key2.generate_keypair()

        # Sign with Dilithium3
        message = b"Cross-algorithm test"
        signature = did_key2.sign(message)

        # Try to verify with Dilithium2 DID
        is_valid = QuantumSafeDIDKey.verify(did1, message, signature)
        assert is_valid is False


class TestPerformance:
    """Performance and benchmark tests."""

    def test_key_generation_reasonable_time(self):
        """Test that key generation completes in reasonable time."""
        import time

        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)

        start = time.time()
        did_key.generate_keypair()
        duration = time.time() - start

        # Should complete in less than 1 second
        assert duration < 1.0

    def test_signing_reasonable_time(self):
        """Test that signing completes in reasonable time."""
        import time

        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()

        message = b"Performance test"

        start = time.time()
        did_key.sign(message)
        duration = time.time() - start

        # Should complete in less than 0.5 seconds
        assert duration < 0.5

    def test_verification_reasonable_time(self):
        """Test that verification completes in reasonable time."""
        import time

        did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
        did_key.generate_keypair()
        did = did_key.create_did()

        message = b"Performance test"
        signature = did_key.sign(message)

        start = time.time()
        QuantumSafeDIDKey.verify(did, message, signature)
        duration = time.time() - start

        # Should complete in less than 0.5 seconds
        assert duration < 0.5


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
