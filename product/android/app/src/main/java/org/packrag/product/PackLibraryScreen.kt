package org.packrag.product

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import org.packrag.packs.PackImportStage
import java.time.LocalDate

internal fun packDisplayName(pack: PackRow): String {
    val overview = authenticatedOverview(pack) ?: return "Knowledge pack"
    // Display label for the exact bundled sample. Other packs use their own declared names.
    if (pack.id == "org.packrag.dev.labour.l3" &&
        pack.hash == "93cfe387cd6a98a09d451153d277c67696f7ca458f304785d18fa3865aa02568") {
        return "Moroccan Labour Code"
    }
    return overview.name.ifBlank { "Knowledge pack" }
}

@Composable
internal fun PackLibraryScreen(state: UiState, onImport: () -> Unit, onDetails: (PackRow) -> Unit) {
    Text("Choose the documents PackRAG can use to answer your questions.",
        style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
    ProductButton(
        onImport,
        enabled = !state.busy,
        modifier = Modifier.fillMaxWidth().testTag("import-kpack"),
    ) {
        ProductIcon(R.drawable.pr_add)
        Spacer(Modifier.width(8.dp))
        Text("Import a pack")
    }
    if (state.busy) {
        Column(Modifier.fillMaxWidth().semantics { liveRegion = LiveRegionMode.Polite },
            verticalArrangement = Arrangement.spacedBy(8.dp)) {
            val label = when (state.packImportEvents.lastOrNull()?.stage) {
                PackImportStage.SELECTED_DOCUMENT_COPY -> "Copying the pack…"
                PackImportStage.REGISTRY_COMMIT -> "Finishing import…"
                null -> "Updating packs…"
                else -> "Checking the pack…"
            }
            Text(label, modifier = Modifier.testTag("operation-status"))
            LinearProgressIndicator(Modifier.fillMaxWidth())
        }
    } else {
        packOperationFeedback(state)?.let {
            NoticeCard(it.first, it.second, Modifier.testTag("operation-status").semantics { liveRegion = LiveRegionMode.Polite })
        }
    }
    if (state.installed.isEmpty() && !state.busy) {
        NoticeCard("No packs installed", "Choose a .kpack file from Downloads → PackRAG.")
    }
    val active = state.installed.filter { it.active }
    val inactive = state.installed.filterNot { it.active }
    if (active.isNotEmpty()) {
        PackGroup("In use", active, state.busy, onDetails)
    }
    if (inactive.isNotEmpty()) {
        PackGroup("Available on this device", inactive, state.busy, onDetails)
    }
}

@Composable
private fun PackGroup(title: String, packs: List<PackRow>, busy: Boolean, onDetails: (PackRow) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(title, modifier = Modifier.semantics { heading() }, style = MaterialTheme.typography.titleMedium)
        packs.forEach { pack ->
            val subtitle = if (authenticatedOverview(pack) == null) "Couldn’t check this pack" else "Version ${pack.version}"
            MenuRow(
                packDisplayName(pack), R.drawable.pr_packs, { onDetails(pack) },
                Modifier.testTag("details-${pack.tag}"), subtitle = subtitle, enabled = !busy,
            )
        }
    }
}

@Composable
internal fun PackActions(pack: PackRow, busy: Boolean, model: PackRagViewModel) {
    val overview = authenticatedOverview(pack)
    val colors = MaterialTheme.colorScheme
    val trust = when (pack.trust) {
        "DEVELOPMENT_UNSIGNED" -> "Publisher unverified"
        "VERIFIED" -> "Signature checked"
        else -> "Needs verification"
    }
    Surface(
        shape = RoundedCornerShape(14.dp),
        color = if (pack.active) colors.primaryContainer else colors.surfaceContainer,
        contentColor = if (pack.active) colors.onPrimaryContainer else colors.onSurface,
    ) {
        Row(Modifier.padding(horizontal = 12.dp, vertical = 9.dp), horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically) {
            if (pack.active) ProductIcon(R.drawable.pr_check)
            Text(if (pack.active) "In use" else "Installed", style = MaterialTheme.typography.labelLarge)
        }
    }
    Text(trust, style = MaterialTheme.typography.bodyMedium, color = colors.onSurfaceVariant)
    if (overview != null && PackFreshness(overview.identity, overview.updateCheckAfter).advisoryAt(LocalDate.now().toString())) {
        Text("An update check is due for this pack.", style = MaterialTheme.typography.bodyMedium, color = colors.onSurfaceVariant)
    }
    if (pack.active) {
        OutlinedButton(
            onClick = { model.deactivate(pack.id) },
            enabled = !busy, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp).testTag("deactivate-${pack.tag}"),
        ) { Text("Turn off this pack") }
    } else {
        ProductButton(
            onClick = { model.activate(pack.id, pack.version) },
            enabled = !busy, modifier = Modifier.fillMaxWidth().testTag("activate-${pack.tag}"),
        ) { Text("Use this pack") }
    }
    if (pack.active && pack.previous != null) {
        TextButton(
            onClick = { model.rollback(pack.id) },
            enabled = !busy, modifier = Modifier.heightIn(min = 48.dp).testTag("rollback-${pack.tag}"),
        ) { Text("Use previous version") }
    }
    TextButton(
        onClick = { model.requestRemove(pack.id, pack.version) },
        enabled = !busy, modifier = Modifier.heightIn(min = 48.dp).testTag("remove-${pack.tag}"),
        colors = ButtonDefaults.textButtonColors(contentColor = colors.error),
    ) { Text("Remove pack") }
}

private fun packOperationFeedback(state: UiState): Pair<String, String>? {
    val code = state.message.substringBefore(':')
    return when (code) {
        "DOCUMENT_READ_FAILED", "SNAPSHOT_COPY_FAILED" ->
            "Couldn’t read the file" to "Choose the pack again and check that the file is stored on this device."
        "ARCHIVE_REJECTED", "MANIFEST_PROFILE_REJECTED", "PAYLOAD_REJECTED", "DATABASE_INDEX_REJECTED" ->
            "This pack couldn’t be opened" to "Choose a complete .kpack file built for this version of PackRAG."
        "SIGNATURE_OR_MANIFEST_REJECTED" ->
            "This pack couldn’t be verified" to "Get another copy from the person or organization that supplied it."
        "POLICY_REJECTED" ->
            "This pack isn’t supported here" to "Choose a pack approved for this build."
        "REGISTRY_CHANGE_REJECTED", "REGISTRY_RECOVERY_REQUIRED", "OPERATION_FAILED" ->
            "Couldn’t finish the pack change" to "Check which packs are listed before trying again."
        else -> if (state.packImportEvents.isNotEmpty() && state.decision == null) {
            "Pack imported" to "It’s ready to use in chat."
        } else null
    }
}
