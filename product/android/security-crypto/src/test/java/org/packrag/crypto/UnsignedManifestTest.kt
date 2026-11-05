package org.packrag.crypto

import org.junit.Assert.*
import org.junit.Test

class UnsignedManifestTest {
    @Test fun unsignedParsingChecksFormatWithoutClaimingIdentity() {
        val raw=RawManifestVerifier.canonical("""{"publisher":{"name":"unverified"},"pack_id":"org.example.test"}""")
        assertEquals("org.example.test",RawManifestVerifier.parseUnsigned(raw).getString("pack_id"))
        assertThrows(IllegalArgumentException::class.java) { RawManifestVerifier.parseUnsigned(raw+byteArrayOf(32)) }
        assertThrows(IllegalArgumentException::class.java) { RawManifestVerifier.parseUnsigned(ByteArray(0)) }
        assertThrows(Exception::class.java) { RawManifestVerifier.parseUnsigned("{\"a\":1,\"a\":2}".toByteArray()) }
        assertThrows(IllegalArgumentException::class.java) { RawManifestVerifier.verify(raw,ByteArray(64),listOf(ByteArray(32))) }
    }
}
