package org.packrag.model

import java.time.LocalDate
import java.text.Normalizer
import java.util.Locale

data class Query(val raw: String, val asOf: String, val jurisdiction: String? = null, val currentLaw: Boolean = false) {
    init { require(raw.isNotBlank()); LocalDate.parse(asOf) }
}

fun normalizeQuery(text: String): String = Normalizer.normalize(text, Normalizer.Form.NFKC)
    .replace("\u0640", "").replace(Regex("[\u064b-\u065f\u0670]"), "")
    .lowercase(Locale.ROOT).replace(Regex("[\\u0009-\\u000d\\u001c-\\u0020\\u0085\\u00a0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000]+"), " ").trim(' ')

data class Chunk(
    val id: String, val sourceId: String, val title: String, val sourceTitle: String, val section: String?,
    val locator: String, val canonicalText: String, val textSha256: String, val originalSha256: String,
    val denseRow: Int, val jurisdiction: String?, val sourceFrom: String?, val sourceUntil: String?,
    val effectiveFrom: String?, val effectiveUntil: String?, val legalStatus: String?,
    val publisher: String, val canonicalUri: String?, val language: String,
)

fun eligible(chunk: Chunk, query: Query): Boolean {
    if (query.jurisdiction != null && chunk.jurisdiction != query.jurisdiction) return false
    val start = listOfNotNull(chunk.sourceFrom, chunk.effectiveFrom).maxOrNull()
    val end = listOfNotNull(chunk.sourceUntil, chunk.effectiveUntil).minOrNull()
    if ((start != null && query.asOf < start) || (end != null && query.asOf >= end)) return false
    return !(query.currentLaw && chunk.legalStatus in setOf("repealed", "superseded"))
}
