package org.packrag.sources

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.unit.dp
import org.packrag.model.*
import java.util.Locale

@Composable
private fun Lines(values: List<DetailLine>, prefix: String = "") {
    values.forEach { Text("$prefix${it.label}: ${it.value}", style = MaterialTheme.typography.bodyMedium) }
}

@Composable
private fun Canonical(text: String, language: String?, tag: String) {
    val arabic = language?.substringBefore('-')?.lowercase(Locale.ROOT) == "ar"
    SelectionContainer {
        Text(
            text,
            modifier = Modifier.fillMaxWidth().testTag(tag),
            style = MaterialTheme.typography.bodyLarge.copy(
                textDirection = if (arabic) TextDirection.ContentOrRtl else TextDirection.ContentOrLtr,
            ),
        )
    }
}

@Composable
fun SourceScreen(value: SourceRecord) {
    var detailsOpen by rememberSaveable(value.pack.manifestSha256, value.chunkId, value.evidenceId) { mutableStateOf(false) }
    val location = value.location
    val page = location?.pageStart?.let { start ->
        val end = location.pageEnd
        if (end != null && end != start) "Pages $start–$end" else "Page $start"
    }
    Column(Modifier.fillMaxWidth().testTag("source-reader"), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Cited passage", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
            Text(value.title, style = MaterialTheme.typography.headlineMedium, modifier = Modifier.semantics { heading() })
            val section = location?.section?.takeIf { it.isNotBlank() && !value.title.contains(it, ignoreCase = true) }
            listOfNotNull(section, page).takeIf { it.isNotEmpty() }?.let {
                Text(it.joinToString(" · "), style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(20.dp),
            color = MaterialTheme.colorScheme.surface,
            border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
        ) {
            Column(Modifier.padding(18.dp)) {
                Canonical(value.canonicalText, value.canonicalLanguage, "source-canonical-text")
            }
        }
        if (value.generatorRepresentation?.text?.let { it != value.canonicalText } == true) {
            Text("This is the original passage. A different rendering was used to prepare the answer.",
                style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        TextButton(
            onClick = { detailsOpen = !detailsOpen },
            modifier = Modifier.heightIn(min = 48.dp).testTag("source-details-toggle"),
        ) { Text(if (detailsOpen) "Hide source details" else "Source details") }
        if (detailsOpen) SourceTechnicalDetails(value)
    }
}

@Composable
private fun SourceTechnicalDetails(value: SourceRecord) {
    Column(
        Modifier.fillMaxWidth().testTag("source-details"),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text("Publication and pack record", style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
        Lines(sourceLines(value))
        if (value.attribution?.snapshotPath == null) {
            Text("The pack supplied the passage and its original-document reference.",
                style = MaterialTheme.typography.bodyMedium)
        }
        val rendering = value.generatorRepresentation
        if (rendering != null) {
            Text("Text used for the answer", style = MaterialTheme.typography.titleMedium)
            Lines(listOf(DetailLine("Language", rendering.language), DetailLine("Method", rendering.derivationMethod),
                DetailLine("SHA-256", rendering.textSha256), DetailLine("Derivation source", unknown(rendering.derivationSource)),
                DetailLine("Reviewer assertion", unknown(rendering.reviewerId)), DetailLine("Reviewed at", unknown(rendering.reviewedAt))))
            if (rendering.text == value.canonicalText) {
                Text("Generation used the exact canonical text above.", modifier = Modifier.testTag("source-generator-text"))
            } else {
                Canonical(rendering.text, rendering.language, "source-generator-text")
            }
        }
        Lines(conflictLines(value.conflicts))
        value.originRecords.forEachIndexed { index, origin ->
            Text("Pack record ${index + 1}", style = MaterialTheme.typography.titleMedium)
            Lines(listOf(
                DetailLine("Pack", "${origin.identity.packId}@${origin.identity.version}"),
                DetailLine("Manifest SHA-256", origin.identity.manifestSha256),
                DetailLine("Source", origin.chunk.sourceId),
                DetailLine("Chunk", origin.chunk.id),
                DetailLine("Locator", origin.chunk.locator),
                DetailLine("Publisher", origin.chunk.publisher),
                DetailLine("Canonical SHA-256", origin.chunk.textSha256),
                DetailLine("Original SHA-256", origin.chunk.originalSha256),
            ))
            Lines(attributionLines(origin.chunk.attribution) + validityLines(validityProvenance(origin.chunk)) +
                metadataLines(origin.metadata) + conflictLines(origin.conflicts))
            if (origin.chunk.canonicalText != value.canonicalText || origin.chunk.language != value.canonicalLanguage) {
                Canonical(origin.chunk.canonicalText, origin.chunk.language, "source-origin-$index")
            }
            origin.derived.forEach { derived ->
                Lines(listOf(
                    DetailLine("Available rendering", "${derived.language} · ${derived.derivationMethod}"),
                    DetailLine("Rendering SHA-256", derived.textSha256),
                    DetailLine("Derivation source", unknown(derived.derivationSource)),
                    DetailLine("Reviewer assertion", unknown(derived.reviewerId)),
                    DetailLine("Reviewed at", unknown(derived.reviewedAt)),
                ))
            }
        }
    }
}

@Composable
fun PackDetailsScreen(value: PackDetails, title: String = value.name, actions: @Composable () -> Unit = {}) {
    var showSources by rememberSaveable(value.identity.manifestSha256) { mutableStateOf(false) }
    var showTechnical by rememberSaveable(value.identity.manifestSha256) { mutableStateOf(false) }
    var page by rememberSaveable(value.identity.manifestSha256) { mutableIntStateOf(0) }
    Text(title, style = MaterialTheme.typography.headlineMedium, modifier = Modifier.semantics { heading() })
    val sourceCount = "${value.sources.size} ${if (value.sources.size == 1) "source" else "sources"}"
    Text("Version ${value.identity.version} · $sourceCount",
        style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant,
        modifier = Modifier.testTag("pack-details-verified"))
    value.languages.map { Locale.forLanguageTag(it).displayLanguage.ifBlank { it } }
        .takeIf { it.isNotEmpty() }?.let { Text(it.joinToString(" · "), style = MaterialTheme.typography.bodyMedium) }
    actions()
    TextButton(onClick = { showSources = !showSources }, modifier = Modifier.heightIn(min = 48.dp).testTag("pack-sources-toggle")) {
        Text(if (showSources) "Hide sources" else "Browse sources")
    }
    if (showSources) {
        val pages = (value.sources.size + 9) / 10
        if (pages > 1) Text("Page ${page + 1} of $pages", style = MaterialTheme.typography.labelMedium)
        value.sources.drop(page * 10).take(10).forEach { source ->
            Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text(source.title, style = MaterialTheme.typography.titleMedium)
                val attribution = source.attribution
                val info = listOfNotNull(
                    source.language.takeIf { it.isNotBlank() }?.let {
                        Locale.forLanguageTag(it).getDisplayLanguage(Locale.getDefault()).ifBlank { it }
                    },
                    attribution.license?.takeIf { it.isNotBlank() },
                )
                if (info.isNotEmpty()) Text(info.joinToString(" · "), style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
                if (showTechnical) Lines(listOf(
                    DetailLine("Source ID", source.sourceId), DetailLine("Original SHA-256", source.originalSha256),
                    DetailLine("Source start", unknown(source.sourceFrom)), DetailLine("Source end", unknown(source.sourceUntilExcl)),
                    DetailLine("Jurisdiction", unknown(source.jurisdiction)), DetailLine("Legal status", unknown(source.legalStatus)),
                    DetailLine("Authority assertion", unknown(source.authorityRank)), DetailLine("Version", unknown(source.documentVersion)),
                    DetailLine("Issued at", unknown(source.issuedAt)),
                ) + attributionLines(attribution))
            }
            HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
        }
        if (page > 0) TextButton(onClick = { page-- }) { Text("Previous sources") }
        if (page + 1 < pages) TextButton(onClick = { page++ }) { Text("Next sources") }
    }
    TextButton(onClick = { showTechnical = !showTechnical }, modifier = Modifier.heightIn(min = 48.dp).testTag("pack-technical-toggle")) {
        Text(if (showTechnical) "Hide technical details" else "Technical details")
    }
    if (showTechnical) {
        Lines(listOf(
            DetailLine("Name in pack record", value.name),
            DetailLine("Publisher assertion", value.publisherName),
            DetailLine("Pack identity", "${value.identity.packId}@${value.identity.version}"),
            DetailLine("Manifest SHA-256", value.identity.manifestSha256),
            DetailLine("Signing key", value.publisherKeyId),
            DetailLine("Domain", value.domain),
            DetailLine("Languages", value.languages.joinToString()),
            DetailLine("Jurisdictions", value.jurisdictions.joinToString()),
            DetailLine("Released", value.releaseTimestamp),
            DetailLine("Update check due", value.updateCheckAfter),
            DetailLine("Transport bytes", value.transportBytes.toString()),
            DetailLine("Payload bytes", value.payloadBytes.toString()),
            DetailLine("Manifest bytes", value.manifestBytes.toString()),
            DetailLine("Passages", value.chunkCount.toString()),
            DetailLine("Calibration assertion", value.calibrationStatus),
            DetailLine("Embedding profile assertion", value.embeddingProfileJson),
            DetailLine("Build assertions", value.buildJson),
            DetailLine("Calibration assertions", value.calibrationJson),
        ))
    }
}
