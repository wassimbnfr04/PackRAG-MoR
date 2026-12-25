package org.packrag.runtime

import org.packrag.embedding.GraniteEncoder
import org.packrag.generator.GeneratorBackend
import org.packrag.model.Answer
import org.packrag.model.PackIdentity
import org.packrag.model.Query
import org.packrag.model.SourceRecord
import org.packrag.model.eligible
import org.packrag.model.validityProvenance
import org.packrag.model.sourceMetadata
import org.packrag.packs.PackRegistry
import org.packrag.retrieval.Retrieval
import java.util.concurrent.atomic.AtomicLong

/** Trace exposes numeric metadata and final output only, never a raw reasoning buffer. */
data class RuntimeTrace(val answer: Answer, val selected: List<String>, val prefillTokens: Int = 0,
    val evidenceTokens: Int = 0, val emittedTokens: Int = 0, val reasoningTokens: Int? = null,
    val finalAndTerminalTokens: Int? = null, val prefillMs: Double? = null, val decodeWallMs: Double? = null,
    val firstEmittedTokenMs: Double? = null, val totalMs: Double, val initializationMs: Double = 0.0)

class PackRag(private val registry: PackRegistry, private val encoder: GraniteEncoder, private val generator: GeneratorBackend) {
    private val cancellation = AtomicLong(0)
    @Synchronized fun ask(query: Query, cancelled: () -> Boolean = { false }): RuntimeTrace = registry.withSnapshot { packs -> askFrozen(query,packs,cancelled) }
    private fun askFrozen(query: Query, packs: List<org.packrag.packs.ActivePack>, cancelled: () -> Boolean): RuntimeTrace {
        val start = System.nanoTime()
        val ticket = cancellation.get()
        fun elapsed() = (System.nanoTime() - start) / 1e6
        if (packs.isEmpty()) return RuntimeTrace(Answer("NO_ACTIVE_PACK"), emptyList(), totalMs = elapsed())
        try {
            val retrieved = Retrieval.retrieve(packs, query, encoder.encode(query.normalized))
            if (ticket != cancellation.get() || cancelled()) return RuntimeTrace(Answer("CANCELLED"), emptyList(), totalMs = elapsed())
            if (retrieved.ambiguous) return RuntimeTrace(Answer("IDENTIFIER_AMBIGUOUS"), emptyList(), totalMs = elapsed())
            if (retrieved.candidates.none { it.relevant }) return RuntimeTrace(Answer("NO_RELEVANT_EVIDENCE"), emptyList(), totalMs = elapsed())
            val prepared = Prompt.prepare(query, packs, retrieved.candidates, generator)
            require(prepared.evidence.all { eligible(it.chunk, query) } && prepared.evidence.any { it.relevant })
            require(packs.map { it.manifestHash } == registry.snapshot().map { it.manifestHash })
            val emission = generator.generate(prepared.tokens, prepared.maximum) { ticket != cancellation.get() || cancelled() }
            try {
                val closing = generator.tokenize("</think>").single()
                val partition = emission.emitted.indexOf(closing).takeIf { it >= 0 }?.plus(1)
                val output = if (emission.stop == 2) ValidatedOutput("CANCELLED") else OutputValidator.validate(
                    emission.buffer.toString(Charsets.UTF_8), prepared.evidence.indices.map { "S${it + 1}" }.toSet(), emission.stop == 1)
                val sources = output.citations.map { id ->
                    val candidate = prepared.evidence[id.drop(1).toInt() - 1]
                    SourceRecord(id, candidate.chunk.canonicalText, candidate.chunk.sourceTitle, candidate.chunk.locator,
                        candidate.chunk.publisher, PackIdentity(candidate.pack.id, candidate.pack.version, candidate.pack.manifestHash),
                        validityProvenance(candidate.chunk), sourceMetadata(candidate.chunk,
                            candidate.pack.manifest.getJSONObject("publisher").getString("key_id"),candidate.pack.relations),candidate.conflicts,
                        candidate.chunk.language,candidate.chunk.textSha256,prepared.representations[id.drop(1).toInt()-1])
                }
                return RuntimeTrace(Answer(output.state, output.text, sources), prepared.evidence.map { it.chunk.id },
                    prepared.tokens.size, prepared.evidenceTokens, emission.emitted.size, partition,
                    partition?.let { emission.emitted.size - it }, emission.prefillMs, emission.decodeWallMs,
                    emission.firstEmittedTokenMs.takeIf { it >= 0 }, elapsed())
            } finally { emission.buffer.fill(0) }
        } catch (failure: AdmissionFailure) {
            return RuntimeTrace(Answer(failure.state), emptyList(), totalMs = elapsed())
        }
    }
    fun cancel() { cancellation.incrementAndGet(); generator.cancel() }
}
