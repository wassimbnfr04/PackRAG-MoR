package org.packrag.model

object ProductProfile {
    const val CONTEXT = 2048
    const val PREFILL = 1536
    const val GENERATED = 512
    const val EVIDENCE = 1200
    const val EVIDENCE_CHUNKS = 4
    const val SPARSE_K = 24
    const val DENSE_K = 24
    const val RRF_K = 60
    const val LOCAL_FUSED_CAP = 16
    const val CROSS_PACK_CAP = 32
    const val EMBEDDING_DIM = 384
}

data class PackIdentity(val packId: String, val version: String, val manifestSha256: String)
data class SourceRecord(val evidenceId: String, val canonicalText: String, val title: String,
                        val locator: String, val publisher: String, val pack: PackIdentity,
                        val validity: ValidityProvenance? = null)
data class Answer(val state: String, val text: String? = null, val sources: List<SourceRecord> = emptyList())
