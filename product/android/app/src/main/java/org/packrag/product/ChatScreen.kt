package org.packrag.product

import android.content.ClipData
import android.content.ClipboardManager
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.LinkAnnotation
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextLinkStyles
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import org.packrag.model.SourceRecord

private val CitationPattern = Regex("""\[(S[1-9][0-9]*)]""")

@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun ChatScreen(
    state: UiState,
    turns: List<ChatTurn>,
    question: String,
    onQuestion: (String) -> Unit,
    filtersActive: Boolean,
    onAsk: () -> Unit,
    onCancel: () -> Unit,
    onNewChat: () -> Unit,
    onPacks: () -> Unit,
    onAssets: () -> Unit,
    onSettings: () -> Unit,
    onFilters: () -> Unit,
    onSource: (String, SourceRecord) -> Unit,
) {
    var menuOpen by rememberSaveable { mutableStateOf(false) }
    var newChatConfirmation by rememberSaveable { mutableStateOf(false) }
    val keyboard = LocalSoftwareKeyboardController.current
    val focus = LocalFocusManager.current
    val submit = {
        focus.clearFocus()
        keyboard?.hide()
        onAsk()
    }
    val shown = if (turns.isEmpty() && state.completedResultId != null && state.submission != null && state.answer != null) {
        listOf(ChatTurn(state.completedResultId, state.submission, state.answer))
    } else turns
    val pending = state.submission?.takeIf { state.busy }
    val listState = rememberLazyListState()
    var lastScrollKey by rememberSaveable { mutableStateOf<String?>(null) }
    val newest = shown.lastOrNull()?.resultId
    val scrollKey = if (pending != null) "pending-$newest-${pending.query.raw}" else newest
    LaunchedEffect(scrollKey, state.inputError) {
        if (state.inputError != null) {
            listState.scrollToItem(shown.size.coerceAtLeast(1))
        } else if (scrollKey != null && lastScrollKey != scrollKey) {
            listState.scrollToItem(if (pending != null) shown.size else shown.lastIndex)
            lastScrollKey = scrollKey
        }
    }

    Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally) {
        ChatHeader(
            state,
            onMenu = { focus.clearFocus(); menuOpen = true },
            onPacks = onPacks,
            onNewChat = {
                if (shown.isNotEmpty() || question.isNotBlank()) newChatConfirmation = true else onNewChat()
            },
        )
        LazyColumn(
            modifier = Modifier.weight(1f).widthIn(max = 680.dp).fillMaxWidth().testTag("product-body"),
            state = listState,
            contentPadding = PaddingValues(horizontal = 20.dp, vertical = 22.dp),
            verticalArrangement = Arrangement.spacedBy(22.dp),
        ) {
            if (shown.isEmpty() && pending == null) {
                item("welcome") { WelcomeCard(state, onPacks, onAssets) }
            }
            items(shown, key = { it.resultId }) { turn ->
                Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
                    QuestionBubble(turn.submission.query.raw, Modifier.testTag("user-${turn.resultId}"))
                    AnswerBlock(
                        turn, latest = turn.resultId == state.completedResultId, sourceEnabled = !state.busy,
                        onSource = { onSource(turn.resultId, it) }, onPacks = onPacks, onAssets = onAssets,
                        needsOfflineSetup = state.needsOfflineSetup,
                    )
                }
            }
            if (pending != null) {
                item("pending") {
                    Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
                        QuestionBubble(pending.query.raw)
                        Row(
                            Modifier.fillMaxWidth().semantics { liveRegion = LiveRegionMode.Polite },
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            CircularProgressIndicator(modifier = Modifier.size(22.dp), strokeWidth = 2.dp)
                            Column {
                                Text("Preparing your answer", style = MaterialTheme.typography.titleMedium)
                                Text("On this device. The first answer may take a few minutes.",
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                    }
                }
            }
            if (state.inputError != null) {
                item("input-error") {
                    NoticeCard("Check your question", inputHelp(state.inputError),
                        Modifier.testTag("query-input-error").semantics { liveRegion = LiveRegionMode.Polite })
                }
            } else if (state.answer != null && state.completedResultId == null && !state.busy) {
                item("status") {
                    AnswerNotice(state.answer.state, Modifier.testTag("answer-guidance"),
                        state.needsOfflineSetup, onPacks, onAssets)
                }
            }
        }
        Composer(
            question, onQuestion, busy = state.busy, answering = pending != null, filtersActive = filtersActive,
            onAsk = submit, onCancel = onCancel, onFilters = { focus.clearFocus(); onFilters() },
        )
    }

    if (menuOpen) {
        ModalBottomSheet(
            onDismissRequest = { menuOpen = false },
            sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true),
            containerColor = MaterialTheme.colorScheme.background,
        ) {
            Column(
                Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(start = 20.dp, end = 20.dp, bottom = 24.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Text("PackRAG", style = MaterialTheme.typography.titleLarge, modifier = Modifier.semantics { heading() })
                MenuRow("Knowledge packs", R.drawable.pr_packs, { menuOpen = false; onPacks() },
                    Modifier.testTag("menu-packs"), enabled = !state.busy, subtitle = "Choose what PackRAG can draw on")
                MenuRow("Offline files", R.drawable.pr_device, { menuOpen = false; onAssets() },
                    Modifier.testTag("local-assets-open"), enabled = !state.busy, subtitle = "Set up on-device answers")
                MenuRow("Settings", R.drawable.pr_settings, { menuOpen = false; onSettings() },
                    Modifier.testTag("settings-open"), enabled = !state.busy)
            }
        }
    }

    if (newChatConfirmation) {
        AlertDialog(
            onDismissRequest = { newChatConfirmation = false },
            title = { Text("Start a new chat?") },
            text = { Text("This clears the draft and messages in this session.") },
            confirmButton = {
                TextButton(onClick = { newChatConfirmation = false; onNewChat() }, modifier = Modifier.testTag("confirm-new-chat")) {
                    Text("New chat")
                }
            },
            dismissButton = { TextButton(onClick = { newChatConfirmation = false }) { Text("Keep chat") } },
        )
    }
}

@Composable
private fun ChatHeader(state: UiState, onMenu: () -> Unit, onPacks: () -> Unit, onNewChat: () -> Unit) {
    Row(
        Modifier.widthIn(max = 680.dp).fillMaxWidth().heightIn(min = 62.dp).padding(horizontal = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        IconButton(onMenu, modifier = Modifier.size(48.dp).testTag("app-menu")) {
            ProductIcon(R.drawable.pr_menu, "Open menu")
        }
        Column(Modifier.weight(1f).padding(start = 6.dp)) {
            Text("PackRAG", style = MaterialTheme.typography.titleLarge, modifier = Modifier.semantics { heading() })
            Text("On-device assistant", style = MaterialTheme.typography.labelMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.testTag("local-processing"))
        }
        IconButton(onNewChat, enabled = !state.busy, modifier = Modifier.size(48.dp).testTag("new-chat")) {
            ProductIcon(R.drawable.pr_edit, "New chat")
        }
    }
    val active = state.installed.filter { it.active }
    val label = when (active.size) {
        0 -> "Choose a knowledge pack"
        1 -> packDisplayName(active.single())
        else -> "${active.size} active packs"
    }
    Surface(
        onClick = onPacks,
        enabled = !state.busy,
        modifier = Modifier.widthIn(max = 680.dp).fillMaxWidth().padding(horizontal = 20.dp, vertical = 6.dp)
            .testTag("manage-packs"),
        color = MaterialTheme.colorScheme.surfaceContainer,
        shape = RoundedCornerShape(15.dp),
    ) {
        Row(
            Modifier.fillMaxWidth().heightIn(min = 48.dp).padding(horizontal = 14.dp, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            ProductIcon(R.drawable.pr_packs)
            Text(label, Modifier.weight(1f), style = MaterialTheme.typography.labelLarge,
                maxLines = 2, overflow = TextOverflow.Ellipsis)
            ProductIcon(R.drawable.pr_next)
        }
    }
    Spacer(Modifier.height(4.dp))
}

@Composable
private fun WelcomeCard(state: UiState, onPacks: () -> Unit, onAssets: () -> Unit) {
    Column(Modifier.padding(top = 20.dp, bottom = 12.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        AccentTile(R.drawable.pr_book, Modifier.padding(bottom = 4.dp))
        when {
            state.busy -> {
                Text("Getting your packs ready", style = MaterialTheme.typography.headlineMedium, modifier = Modifier.semantics { heading() })
                LinearProgressIndicator(Modifier.fillMaxWidth())
            }
            state.packs.isEmpty() -> {
                Text("Start with a pack", style = MaterialTheme.typography.headlineMedium, modifier = Modifier.semantics { heading() })
                Text("A knowledge pack gives PackRAG documents to look up and cite in its answers.",
                    style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.testTag("active-packs-empty"))
                ProductButton(onPacks, modifier = Modifier.testTag("welcome-packs")) { Text("Choose a pack") }
                if (state.needsOfflineSetup) {
                    TextButton(onAssets, modifier = Modifier.heightIn(min = 48.dp).testTag("welcome-assets")) {
                        Text("Set up offline files")
                    }
                }
            }
            state.needsOfflineSetup -> {
                Text("Set up offline answers", style = MaterialTheme.typography.headlineMedium, modifier = Modifier.semantics { heading() })
                Text("Your pack is ready. Add the model files that let PackRAG answer on this phone.",
                    style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                ProductButton(onAssets, modifier = Modifier.testTag("welcome-assets")) { Text("Set up offline files") }
            }
            else -> {
                Text("Ask your pack", style = MaterialTheme.typography.headlineMedium, modifier = Modifier.semantics { heading() })
                Text("Describe what you want to know. Tap a source in the answer to read the passage it came from.",
                    style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

@Composable
private fun QuestionBubble(question: String, modifier: Modifier = Modifier) {
    Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterEnd) {
        Surface(
            modifier = modifier.fillMaxWidth(0.88f),
            color = MaterialTheme.colorScheme.primaryContainer,
            contentColor = MaterialTheme.colorScheme.onPrimaryContainer,
            shape = RoundedCornerShape(topStart = 22.dp, topEnd = 22.dp, bottomStart = 22.dp, bottomEnd = 7.dp),
        ) {
            Text(question, Modifier.padding(horizontal = 16.dp, vertical = 12.dp),
                style = MaterialTheme.typography.bodyLarge.copy(textDirection = TextDirection.Content))
        }
    }
}

@Composable
private fun AnswerBlock(
    turn: ChatTurn, latest: Boolean, sourceEnabled: Boolean, onSource: (SourceRecord) -> Unit,
    onPacks: () -> Unit, onAssets: () -> Unit, needsOfflineSetup: Boolean,
) {
    val answer = turn.answer
    val context = LocalContext.current
    Column(Modifier.fillMaxWidth().testTag("assistant-${turn.resultId}"), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        val text = answer.text
        if (text != null) {
            val accent = MaterialTheme.colorScheme.primary
            val linkBackground = MaterialTheme.colorScheme.primaryContainer
            val annotated = buildAnnotatedString {
                append(text)
                if (sourceEnabled) {
                    val sources = answer.sources.associateBy { it.evidenceId }
                    CitationPattern.findAll(text).forEach { match ->
                        val source = sources[match.groupValues[1]] ?: return@forEach
                        addLink(LinkAnnotation.Clickable(
                            tag = source.evidenceId,
                            styles = TextLinkStyles(style = SpanStyle(color = accent, background = linkBackground,
                                fontWeight = FontWeight.SemiBold)),
                            linkInteractionListener = { onSource(source) },
                        ), match.range.first, match.range.last + 1)
                    }
                }
            }
            Row(verticalAlignment = Alignment.CenterVertically) {
                AccentTile(R.drawable.pr_book, Modifier.size(32.dp))
                Text("PackRAG", Modifier.weight(1f).padding(start = 10.dp), style = MaterialTheme.typography.titleMedium)
                IconButton(
                    onClick = { context.getSystemService(ClipboardManager::class.java)
                        .setPrimaryClip(ClipData.newPlainText("PackRAG answer", text)) },
                    modifier = Modifier.size(48.dp).testTag("copy-answer-${turn.resultId}"),
                ) { ProductIcon(R.drawable.pr_copy, "Copy answer") }
            }
            SelectionContainer {
                Text(annotated, Modifier.testTag("answer-text-${turn.resultId}"),
                    style = MaterialTheme.typography.bodyLarge.copy(textDirection = TextDirection.Content))
            }
        }
        if (answer.state != "ANSWER_ACCEPTED") {
            AnswerNotice(answer.state, Modifier.testTag(if (latest) "answer-guidance" else "answer-guidance-${turn.resultId}"),
                needsOfflineSetup, onPacks, onAssets)
        }
        if (answer.sources.isNotEmpty()) {
            Text(if (answer.sources.size == 1) "Source" else "Sources", Modifier.semantics { heading() },
                style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
            answer.sources.forEach { source ->
                MenuRow(
                    "[${source.evidenceId}] ${source.title}", R.drawable.pr_page, { onSource(source) },
                    Modifier.testTag("source-${turn.resultId}-${source.evidenceId}"), enabled = sourceEnabled,
                )
            }
        }
    }
}

@Composable
private fun AnswerNotice(state: String, modifier: Modifier, needsOfflineSetup: Boolean, onPacks: () -> Unit, onAssets: () -> Unit) {
    val live = modifier.semantics { liveRegion = LiveRegionMode.Polite }
    when (state) {
        "NO_ACTIVE_PACK" -> NoticeCard("Choose a knowledge pack",
            "Add or activate a pack that covers your question.", live, "Open packs", onPacks)
        "NO_RELEVANT_EVIDENCE", "INSUFFICIENT_EVIDENCE" -> NoticeCard("I couldn’t find enough in your packs",
            "Try adding a relevant detail or using a pack that covers the topic.", live, "Open packs", onPacks)
        "OUTPUT_REJECTED" -> NoticeCard("I couldn’t show that answer",
            "Try asking in a different way or use another pack.", live)
        "IDENTIFIER_AMBIGUOUS" -> NoticeCard("More than one source matches",
            "Add the document name or another detail to your question.", live)
        "CANCELLED" -> NoticeCard("Answer stopped", "You can edit the question and send it again.", live)
        "INVALID_QUERY" -> NoticeCard("Check your question", "Check the question and any filters, then try again.", live)
        else -> if (needsOfflineSetup) {
            NoticeCard("Offline files need attention", "Open setup to add or replace the required files.",
                live, "Set up offline files", onAssets)
        } else {
            NoticeCard("PackRAG couldn’t finish", "Try again. You can check your files in Settings if the problem continues.", live)
        }
    }
}

@Composable
private fun Composer(
    question: String, onQuestion: (String) -> Unit, busy: Boolean, answering: Boolean, filtersActive: Boolean,
    onAsk: () -> Unit, onCancel: () -> Unit, onFilters: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    Surface(
        modifier = Modifier.widthIn(max = 680.dp).fillMaxWidth().padding(start = 12.dp, end = 12.dp, bottom = 8.dp)
            .testTag("chat-composer"),
        shape = RoundedCornerShape(24.dp),
        color = colors.surface,
        border = BorderStroke(1.dp, colors.outlineVariant),
        shadowElevation = 2.dp,
    ) {
        Column(Modifier.fillMaxWidth().padding(start = 10.dp, end = 10.dp, top = 6.dp, bottom = 6.dp)) {
            BasicTextField(
                value = question,
                onValueChange = onQuestion,
                modifier = Modifier.fillMaxWidth().testTag("query-question"),
                textStyle = MaterialTheme.typography.bodyLarge.copy(color = colors.onSurface, textDirection = TextDirection.Content),
                cursorBrush = SolidColor(colors.primary),
                minLines = 1,
                maxLines = 4,
                keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Sentences),
                decorationBox = { inner ->
                    Box(Modifier.fillMaxWidth().heightIn(min = 48.dp).padding(horizontal = 8.dp, vertical = 8.dp),
                        contentAlignment = Alignment.CenterStart) {
                        if (question.isEmpty()) {
                            Text("Message PackRAG", color = colors.onSurfaceVariant, style = MaterialTheme.typography.bodyLarge)
                        }
                        inner()
                    }
                },
            )
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                val filterColors = IconButtonDefaults.iconButtonColors(
                    containerColor = if (filtersActive) colors.secondaryContainer else androidx.compose.ui.graphics.Color.Transparent,
                )
                IconButton(onFilters, enabled = !busy, colors = filterColors,
                    modifier = Modifier.size(48.dp).testTag("query-controls-toggle")) {
                    ProductIcon(R.drawable.pr_sliders, if (filtersActive) "Question filters, active" else "Question filters")
                }
                Spacer(Modifier.weight(1f))
                FilledIconButton(
                    onClick = if (answering) onCancel else onAsk,
                    enabled = answering || (!busy && question.isNotBlank()),
                    shape = CircleShape,
                    modifier = Modifier.size(48.dp).testTag(if (answering) "query-cancel" else "query-submit"),
                ) {
                    ProductIcon(if (answering) R.drawable.pr_stop else R.drawable.pr_send,
                        if (answering) "Stop answer" else "Send question")
                }
            }
        }
    }
}

internal fun inputHelp(code: String): String = when (code) {
    "QUERY_TOO_LONG" -> "Shorten the question and send it again."
    "INVALID_QUERY_DATE" -> "In question filters, enter a date in YYYY-MM-DD format."
    "INVALID_QUERY_JURISDICTION" -> "In question filters, use a code such as MA or leave the field blank."
    else -> queryInputGuidance(code)
}
