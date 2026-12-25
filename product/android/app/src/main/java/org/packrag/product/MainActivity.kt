package org.packrag.product

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.provider.DocumentsContract
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import org.packrag.sources.PackDetailsScreen
import org.packrag.sources.SourceScreen
import java.time.LocalDate

private enum class Screen { CHAT, PACKS, OFFLINE_FILES, SETTINGS, FILTERS, SOURCE, SUPPORT }

/** Let Android open the known local folder when the file provider can resolve it. */
private class PackRagDocument : ActivityResultContracts.OpenDocument() {
    override fun createIntent(context: Context, input: Array<String>): Intent =
        super.createIntent(context, input).addCategory(Intent.CATEGORY_OPENABLE).putExtra(
            DocumentsContract.EXTRA_INITIAL_URI,
            DocumentsContract.buildDocumentUri(
                "com.android.externalstorage.documents", "primary:Download/PackRAG",
            ),
        )
}

class MainActivity : ComponentActivity() {
    private val model by viewModels<PackRagViewModel> {
        object : ViewModelProvider.Factory {
            @Suppress("UNCHECKED_CAST")
            override fun <T : ViewModel> create(modelClass: Class<T>): T {
                require(modelClass == PackRagViewModel::class.java)
                return PackRagViewModel(application, ProductConfiguration.launchRoot(application, intent)) as T
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val testLayout = isolatedUiLayout(
            BuildConfig.ALLOW_DEVELOPMENT_PACKS, intent.getStringExtra("packrag.debug.uiTestId"),
            intent.getFloatExtra("packrag.debug.uiTestFontScale", 1f), intent.getIntExtra("packrag.debug.uiTestWidthDp", 0),
        )
        setContent {
            ProductLayoutScope(testLayout) {
                PackRagTheme {
                    Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
                        Box(Modifier.fillMaxSize(), contentAlignment = Alignment.TopCenter) {
                            val width = if (testLayout != null) Modifier.widthIn(max = testLayout.maximumWidthDp.dp) else Modifier
                            Column(
                                width.fillMaxSize().safeDrawingPadding().imePadding().testTag("product-shell"),
                                horizontalAlignment = Alignment.CenterHorizontally,
                            ) {
                                ProductNavigation()
                            }
                        }
                    }
                }
            }
        }
    }

    @Composable
    private fun ProductNavigation() {
        val state by model.state.collectAsStateWithLifecycle()
        val turns by model.turns.collectAsStateWithLifecycle()
        val retained = rememberSaveableStateHolder()
        var screen by rememberSaveable { mutableStateOf(Screen.CHAT) }
        var toolParent by rememberSaveable { mutableStateOf(Screen.CHAT) }
        var question by rememberSaveable { mutableStateOf("") }
        var asOf by rememberSaveable { mutableStateOf(LocalDate.now().toString()) }
        var jurisdiction by rememberSaveable { mutableStateOf("") }
        var currentLaw by rememberSaveable { mutableStateOf(false) }
        var sourceEvidenceId by rememberSaveable { mutableStateOf<String?>(null) }
        var sourceResultId by rememberSaveable { mutableStateOf<String?>(null) }
        var selectedAssetSlot by rememberSaveable { mutableStateOf<String?>(null) }
        val source = chatSource(turns, sourceResultId, sourceEvidenceId)
            ?: capturedSource(state.answer, state.completedResultId, sourceEvidenceId, sourceResultId)
        val packPicker = rememberLauncherForActivityResult(PackRagDocument()) { uri ->
            if (uri != null) model.importPack(uri)
        }
        val assetPicker = rememberLauncherForActivityResult(PackRagDocument()) { uri ->
            val slot = LocalAssetSlot.entries.singleOrNull { it.name == selectedAssetSlot }
            selectedAssetSlot = null
            if (uri != null && slot != null) model.importLocalAsset(slot, uri)
        }

        fun openTool(tool: Screen) {
            toolParent = screen
            screen = tool
        }

        fun goBack() {
            when (screen) {
                Screen.CHAT -> Unit
                Screen.SOURCE -> {
                    sourceEvidenceId = null
                    sourceResultId = null
                    screen = Screen.CHAT
                }
                Screen.PACKS -> {
                    if (state.busy) return
                    if (state.detailRequest != null) model.closeDetails() else screen = Screen.CHAT
                }
                Screen.OFFLINE_FILES -> if (!state.busy) screen = toolParent
                Screen.FILTERS -> screen = toolParent
                Screen.SUPPORT -> screen = Screen.SETTINGS
                Screen.SETTINGS -> screen = Screen.CHAT
            }
        }
        BackHandler(enabled = screen != Screen.CHAT, onBack = ::goBack)
        LaunchedEffect(screen, source, turns.size) {
            if (screen == Screen.SOURCE && source == null && turns.isNotEmpty()) goBack()
        }

        state.decision?.let { PackChangeDialog(it, state.installed, state.busy, model::confirmDecision, model::cancelDecision) }
        when (screen) {
            Screen.CHAT -> retained.SaveableStateProvider("chat") {
                ChatScreen(
                    state = state, turns = turns, question = question, onQuestion = { question = it },
                    filtersActive = currentLaw || jurisdiction.isNotEmpty() || asOf != LocalDate.now().toString(),
                    onAsk = {
                        val prior = model.state.value
                        model.ask(question, asOf, jurisdiction, currentLaw)
                        val current = model.state.value
                        if (current !== prior && current.submission != null) question = ""
                    },
                    onCancel = {
                        if (question.isBlank()) question = state.submission?.query?.raw.orEmpty()
                        model.cancel()
                    },
                    onNewChat = { model.newChat(); question = "" },
                    onPacks = { screen = Screen.PACKS },
                    onAssets = { openTool(Screen.OFFLINE_FILES) },
                    onSettings = { screen = Screen.SETTINGS },
                    onFilters = { openTool(Screen.FILTERS) },
                    onSource = { resultId, record ->
                        sourceEvidenceId = record.evidenceId
                        sourceResultId = resultId
                        screen = Screen.SOURCE
                    },
                )
            }
            Screen.SOURCE -> {
                ScreenHeader("Source", ::goBack, "source-back-answer", "Back to answer") {
                    if (source != null) {
                        IconButton(
                            onClick = {
                                getSystemService(ClipboardManager::class.java)
                                    .setPrimaryClip(ClipData.newPlainText("Source passage", source.canonicalText))
                            },
                            modifier = Modifier.size(48.dp).testTag("copy-source"),
                        ) { ProductIcon(R.drawable.pr_copy, "Copy passage") }
                    }
                }
                ScrollPage {
                    if (source != null) {
                        key(sourceResultId, sourceEvidenceId) { SourceScreen(source) }
                    } else {
                        NoticeCard("This passage is unavailable", "Go back to the chat and open the source from the answer.",
                            actionLabel = "Back to chat", onAction = ::goBack)
                    }
                }
            }
            Screen.PACKS -> {
                val requested = state.detailRequest
                if (requested == null) {
                    ScreenHeader("Knowledge packs", ::goBack, "packs-back-answer", "Back to chat", backEnabled = !state.busy)
                    retained.SaveableStateProvider("pack-library") {
                        ScrollPage {
                            PackLibraryScreen(
                                state,
                                onImport = { packPicker.launch(arrayOf("*/*")) },
                                onDetails = { model.inspectPack(it.id, it.version, it.hash) },
                            )
                        }
                    }
                } else {
                    ScreenHeader("Pack details", ::goBack, "details-back-packs", "Back to knowledge packs", backEnabled = !state.busy)
                    ScrollPage {
                        val details = state.details
                        if (state.busy) {
                            Text("Checking the pack…")
                            LinearProgressIndicator(Modifier.fillMaxWidth())
                        } else if (details != null) {
                            val row = state.installed.singleOrNull { it.identity == requested }
                            PackDetailsScreen(details, title = row?.let(::packDisplayName) ?: details.name) {
                                row?.let { PackActions(it, state.busy, model) }
                            }
                        } else {
                            NoticeCard("Couldn’t read these pack details", "Try checking the pack again.",
                                Modifier.testTag("pack-details-error"), "Try again",
                                { model.inspectPack(requested.packId, requested.version, requested.manifestSha256) })
                        }
                    }
                }
            }
            Screen.OFFLINE_FILES -> {
                ScreenHeader("Offline files", ::goBack, "local-assets-back", backEnabled = !state.busy)
                ScrollPage {
                    LocalAssetsScreen(
                        state, model::checkLocalAssets,
                        onImport = { slot ->
                            selectedAssetSlot = slot.name
                            assetPicker.launch(arrayOf("*/*"))
                        },
                        onCancelImport = model::cancelLocalAssetImport,
                    )
                }
            }
            Screen.SETTINGS -> {
                ScreenHeader("Settings", ::goBack, "settings-back")
                ScrollPage {
                    Text("On this device", style = MaterialTheme.typography.headlineMedium)
                    Text("PackRAG processes your questions on this phone and reads the files you choose.",
                        style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    MenuRow("Offline files", R.drawable.pr_device, { openTool(Screen.OFFLINE_FILES) },
                        Modifier.testTag("settings-offline-files"), subtitle = "Add or check the files for local answers")
                    MenuRow("Question filters", R.drawable.pr_sliders, { openTool(Screen.FILTERS) },
                        Modifier.testTag("settings-filters"), subtitle = "Set a date or region when your pack uses them")
                    MenuRow("Troubleshooting", R.drawable.pr_settings, { screen = Screen.SUPPORT },
                        Modifier.testTag("diagnostics-toggle"), subtitle = "Checks from the last question or pack import")
                }
            }
            Screen.FILTERS -> {
                ScreenHeader("Question filters", ::goBack, "query-controls-back")
                ScrollPage {
                    Text("Use these when your pack organizes sources by date or region.",
                        style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    OutlinedTextField(
                        asOf, { asOf = it }, label = { Text("Reference date") }, supportingText = { Text("YYYY-MM-DD") },
                        singleLine = true, modifier = Modifier.fillMaxWidth().testTag("query-date"),
                    )
                    OutlinedTextField(
                        jurisdiction, { jurisdiction = it }, label = { Text("Region code") }, supportingText = { Text("Optional, for example MA") },
                        singleLine = true, modifier = Modifier.fillMaxWidth().testTag("query-jurisdiction"),
                    )
                    Row(
                        Modifier.fillMaxWidth().heightIn(min = 48.dp).testTag("query-current-law")
                            .toggleable(currentLaw, role = Role.Switch) { currentLaw = it },
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        Text("Current law only", modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
                        Switch(checked = currentLaw, onCheckedChange = null)
                    }
                    ProductButton(::goBack, modifier = Modifier.fillMaxWidth().testTag("filters-done")) { Text("Done") }
                    TextButton(
                        onClick = { asOf = LocalDate.now().toString(); jurisdiction = ""; currentLaw = false },
                        modifier = Modifier.heightIn(min = 48.dp).testTag("filters-reset"),
                    ) { Text("Reset filters") }
                }
            }
            Screen.SUPPORT -> {
                ScreenHeader("Troubleshooting", ::goBack, "support-back")
                ScrollPage {
                    if (state.trace == null && state.packImportEvents.isEmpty()) {
                        NoticeCard("No recent checks", "Ask a question or import a pack to see its checks here.",
                            Modifier.testTag("diagnostics-unavailable"))
                    }
                    state.trace?.let { DiagnosticsPanel(it) }
                    PackImportScreen(state.packImportEvents)
                }
            }
        }
    }
}

@Composable
private fun PackChangeDialog(
    decision: PackDecision, installed: List<PackRow>, busy: Boolean, onConfirm: () -> Unit, onDismiss: () -> Unit,
) {
    val removing = decision.kind == "REMOVE"
    val name = installed.firstOrNull { it.id == decision.id && it.version == decision.version }
        ?.let(::packDisplayName) ?: "this pack"
    AlertDialog(
        onDismissRequest = { if (!busy) onDismiss() },
        title = { Text(if (removing) "Remove pack?" else "Use an older version?") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                Text(if (removing) {
                    "Remove $name from this device. If it’s in use, PackRAG will stop using it in new answers."
                } else {
                    "Version ${decision.version} may be missing changes included in a newer version."
                })
            }
        },
        confirmButton = {
            TextButton(onConfirm, enabled = !busy, modifier = Modifier.heightIn(min = 48.dp).testTag("confirm-pack-change")) {
                Text(if (removing) "Remove" else "Use older version")
            }
        },
        dismissButton = {
            TextButton(onDismiss, enabled = !busy, modifier = Modifier.heightIn(min = 48.dp).testTag("cancel-pack-change")) {
                Text("Cancel")
            }
        },
    )
}
