package org.packrag.product

import android.text.format.Formatter
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

@Composable
internal fun LocalAssetsScreen(
    state: UiState,
    onCheck: () -> Unit,
    onImport: (LocalAssetSlot) -> Unit,
    onCancelImport: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val verified = state.localAssets.count { it.condition == LocalAssetCondition.VERIFIED }
    Text("Set up offline files", style = MaterialTheme.typography.headlineMedium,
        modifier = Modifier.testTag("local-assets-title").semantics { heading() })
    if (verified == LocalAssetSlot.entries.size) {
        NoticeCard("Ready to answer offline", "All four files passed the check on this device.")
    } else {
        Text("Choose the matching files from Downloads → PackRAG. This is a one-time setup.",
            style = MaterialTheme.typography.bodyLarge, color = colors.onSurfaceVariant)
        Text("$verified of ${LocalAssetSlot.entries.size} files checked", style = MaterialTheme.typography.labelLarge)
    }
    val importing = state.localAssetImport
    if (importing != null) {
        AssetImportProgress(importing, onCancelImport)
    } else if (state.busy) {
        Text("Checking files…", modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
        LinearProgressIndicator(Modifier.fillMaxWidth())
    } else {
        localAssetFeedback(state.message)?.let { message ->
            Text(message, modifier = Modifier.testTag("local-assets-message").semantics { liveRegion = LiveRegionMode.Polite },
                style = MaterialTheme.typography.bodyMedium, color = colors.onSurfaceVariant)
        }
    }
    LocalAssetSlot.entries.forEach { slot ->
        val status = state.localAssets.singleOrNull { it.spec.slot == slot }
        val condition = status?.condition ?: LocalAssetCondition.UNCHECKED
        val present = slot in state.presentOfflineFiles
        AssetFileCard(slot, condition, present, state.busy, onImport = { onImport(slot) })
    }
    OutlinedButton(
        onClick = onCheck,
        enabled = !state.busy,
        modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp).testTag("local-assets-check"),
    ) { Text("Check files") }
}

@Composable
private fun AssetFileCard(
    slot: LocalAssetSlot, condition: LocalAssetCondition, present: Boolean, busy: Boolean, onImport: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val context = LocalContext.current
    val verified = condition == LocalAssetCondition.VERIFIED
    val fileName = slot.relativePath.substringAfterLast('/')
    val cardTitle = when (slot) {
        LocalAssetSlot.GENERATOR -> "Answer model"
        LocalAssetSlot.TEMPLATE -> "Chat template"
        LocalAssetSlot.TOKENIZER -> "Search tokenizer"
        LocalAssetSlot.ENCODER -> "Search model"
    }
    val status = when (condition) {
        LocalAssetCondition.VERIFIED -> "Checked and ready"
        LocalAssetCondition.UNCHECKED -> if (present) "On device · check available" else "File needed"
        LocalAssetCondition.MISSING -> "File needed"
        else -> "Choose a fresh copy"
    }
    Surface(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp), color = colors.surface,
        border = BorderStroke(1.dp, colors.outlineVariant),
    ) {
        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(
                verticalAlignment = Alignment.Top,
                horizontalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                AccentTile(if (verified) R.drawable.pr_check else R.drawable.pr_page)
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text(cardTitle, style = MaterialTheme.typography.titleMedium)
                    Text(status, style = MaterialTheme.typography.bodyMedium, color = colors.onSurfaceVariant,
                        modifier = Modifier.testTag("local-asset-${slot.name}"))
                    if (!verified && !present) {
                        Text(fileName, style = MaterialTheme.typography.bodyMedium, color = colors.onSurfaceVariant)
                    }
                }
            }
            if (!verified && !present) {
                Text(Formatter.formatFileSize(context, slot.expectedBytes), style = MaterialTheme.typography.labelMedium,
                    color = colors.onSurfaceVariant)
            }
            if (!verified || !present) {
                OutlinedButton(
                    onClick = onImport, enabled = !busy,
                    modifier = Modifier.heightIn(min = 48.dp).testTag("local-asset-import-${slot.name}"),
                ) { Text(if (present) "Replace file" else "Choose file") }
            }
        }
    }
}

@Composable
private fun AssetImportProgress(importing: LocalAssetImportUi, onCancel: () -> Unit) {
    val fraction = (importing.copiedBytes.toDouble() / importing.expectedBytes).toFloat().coerceIn(0f, 1f)
    val copy = importing.stage == LocalAssetImportStage.COPYING
    val finishing = importing.stage == LocalAssetImportStage.COMMITTING || importing.stage == LocalAssetImportStage.COMMITTED
    val label = when {
        importing.cancelRequested -> "Stopping…"
        finishing -> "Saving the file…"
        copy -> "Copying ${importing.slot.label} · ${(fraction * 100).toInt()}%"
        else -> "Checking the file…"
    }
    Column(Modifier.fillMaxWidth().semantics { liveRegion = LiveRegionMode.Polite }, verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(label, modifier = Modifier.testTag("local-asset-import-progress"))
        val indicator = Modifier.fillMaxWidth().testTag("local-asset-import-indicator")
        if (copy) LinearProgressIndicator(progress = { fraction }, modifier = indicator)
        else LinearProgressIndicator(indicator)
        TextButton(onClick = onCancel, enabled = !importing.cancelRequested && !finishing,
            modifier = Modifier.heightIn(min = 48.dp).testTag("local-asset-import-cancel")) { Text("Cancel import") }
    }
}

private fun localAssetFeedback(message: String): String? = when {
    message.contains("installed and verified") -> "File added and checked."
    message.startsWith("Local asset check completed") -> "File check finished."
    message.startsWith("Asset import cancelled") || message.startsWith("Import cancelled") -> "Import cancelled."
    message.contains("Asset import rejected") -> "That file couldn’t be added. Choose the exact file listed for this step."
    message.startsWith("OPERATION_FAILED") -> "Couldn’t check the files. Try again."
    else -> null
}
