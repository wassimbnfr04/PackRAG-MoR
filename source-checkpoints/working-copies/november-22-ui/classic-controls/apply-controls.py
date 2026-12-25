from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1]).resolve(strict=True)
stage = Path(__file__).resolve().parent
assert root.name == "PackRAG-Android-UI-2026-11-22"
app = root / "product/android/app/src/main"
code = app / "java/org/packrag/product"
drawables = app / "res/drawable"
drawables.mkdir(parents=True, exist_ok=True)
icons = stage.parent / "product/android/app/src/main/res/drawable"
for icon in ("menu", "edit", "back", "next", "packs", "page", "copy", "device", "settings", "sliders", "send", "stop", "add"):
    name = f"pr_{icon}.xml"
    shutil.copyfile(icons / name, drawables / name)
shutil.copyfile(stage / "UiControls.kt", code / "UiControls.kt")


def replace_once(text, before, after):
    assert text.count(before) == 1, before[:160]
    return text.replace(before, after, 1)


chat = code / "ChatScreen.kt"
s = chat.read_text(encoding="utf-8")
s = s[:s.index("@Composable fun ChatIcon")] + s[s.index("@Composable fun ChatScreen"):]
for old in (
    "import androidx.compose.foundation.Canvas",
    "import androidx.compose.foundation.background",
    "import androidx.compose.ui.geometry.Offset",
    "import androidx.compose.ui.graphics.drawscope.Stroke",
    "import androidx.compose.ui.platform.LocalDensity",
):
    s = s.replace(old + "\n", "")
s = replace_once(s, "import androidx.compose.foundation.horizontalScroll", """import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.ui.text.LinkAnnotation
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextLinkStyles
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.style.TextDecoration""")
s = replace_once(s, 'semantics{contentDescription="Open app menu"}) { ChatIcon("menu") }', ') { UiIcon(R.drawable.pr_menu,"Open app menu") }')
s = replace_once(s, 'semantics{contentDescription="New chat"}) { ChatIcon("plus") }', ') { UiIcon(R.drawable.pr_edit,"New chat") }')
s = s.replace('.testTag("app-menu").)', '.testTag("app-menu"))').replace('.testTag("new-chat").)', '.testTag("new-chat"))')
s = replace_once(s, '''                Column(Modifier.heightIn(max=240.dp).verticalScroll(rememberScrollState()).padding(12.dp)) {
                    Text("Your local assistant",style=MaterialTheme.typography.titleMedium)
                    ProductButton(onClick={menu=false;onAssets()},enabled=!state.busy,modifier=Modifier.testTag("local-assets-open")){Text("Local model & files")}
                    ProductButton(onClick={menu=false;onImport()},enabled=!state.busy,modifier=Modifier.testTag("menu-import-kpack")){Text("Import knowledge pack")}
                    ProductButton(onClick=onDiagnostics,modifier=Modifier.testTag("diagnostics-toggle")){Text(if(diagnosticsEnabled) "Hide diagnostics" else "Show diagnostics")}
                    ActivePackChips(state.installed,state.busy){menu=false;onInspect(it)}
                    Text("This app processes your question locally.",fontSize=12.sp,modifier=Modifier.testTag("local-processing"))
                }''', '''                Column(
                    Modifier.heightIn(max=240.dp).verticalScroll(rememberScrollState()).padding(10.dp),
                    verticalArrangement=Arrangement.spacedBy(4.dp),
                ) {
                    NavigationRow("Local model & files",R.drawable.pr_device,{menu=false;onAssets()},
                        Modifier.testTag("local-assets-open"),enabled=!state.busy)
                    NavigationRow("Import knowledge pack",R.drawable.pr_add,{menu=false;onImport()},
                        Modifier.testTag("menu-import-kpack"),enabled=!state.busy)
                    NavigationRow(if(diagnosticsEnabled) "Hide diagnostics" else "Show diagnostics",R.drawable.pr_settings,
                        {menu=false;onDiagnostics()},Modifier.testTag("diagnostics-toggle"))
                    if(state.installed.any { it.active }) ActivePackChips(state.installed,state.busy){menu=false;onInspect(it)}
                }''')
s = replace_once(s, '''                        turn.answer.text?.let { Text(it,modifier=Modifier.testTag("answer-text-${turn.resultId}"),fontSize=17.sp,lineHeight=26.sp) }''', '''                        turn.answer.text?.let { answerText ->
                            val sources = turn.answer.sources.associateBy { it.evidenceId }
                            val linkColor = MaterialTheme.colorScheme.onSurface
                            val linkedText = buildAnnotatedString {
                                append(answerText)
                                if (!state.busy) CitationMarker.findAll(answerText).forEach { match ->
                                    val source = sources[match.groupValues[1]] ?: return@forEach
                                    addLink(
                                        LinkAnnotation.Clickable(
                                            tag = source.evidenceId,
                                            styles = TextLinkStyles(style = SpanStyle(color = linkColor,
                                                textDecoration = TextDecoration.Underline, fontWeight = FontWeight.Medium)),
                                            linkInteractionListener = { onSource(turn.resultId,source) },
                                        ),
                                        match.range.first, match.range.last + 1,
                                    )
                                }
                            }
                            Text(linkedText,modifier=Modifier.testTag("answer-text-${turn.resultId}"),fontSize=17.sp,lineHeight=26.sp)
                        }''')
s = replace_once(s, '''                            OutlinedButton(onClick={onSource(turn.resultId,source)},enabled=!state.busy,
                                modifier=Modifier.heightIn(min=48.dp).testTag("source-${turn.resultId}-${source.evidenceId}")) {
                                Text("[${source.evidenceId}] ${source.title}")
                            }''', '''                            NavigationRow("[${source.evidenceId}] ${source.title}",R.drawable.pr_page,
                                { onSource(turn.resultId,source) },
                                Modifier.testTag("source-${turn.resultId}-${source.evidenceId}"),enabled=!state.busy)''')
s = replace_once(s, '''            Surface(color=MaterialTheme.colorScheme.surfaceContainer,shape=RoundedCornerShape(28.dp),modifier=Modifier.padding(horizontal=12.dp,vertical=6.dp).fillMaxWidth().heightIn(max=composerHeight).testTag("chat-composer")) {''', '''            val colors=MaterialTheme.colorScheme
            Surface(color=colors.surfaceContainer,shape=RoundedCornerShape(26.dp),
                border=BorderStroke(1.dp,colors.onSurface.copy(alpha=0.14f)),
                modifier=Modifier.padding(horizontal=12.dp,vertical=6.dp).fillMaxWidth().heightIn(max=composerHeight).testTag("chat-composer")) {''')
start = s.index('                    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {\n                        IconButton(onClick=onImport')
end = s.index('\n                    }', start)+len('\n                    }')
s = s[:start] + '''                    Row(
                        Modifier.fillMaxWidth(),
                        verticalAlignment=Alignment.CenterVertically,
                        horizontalArrangement=Arrangement.spacedBy(8.dp),
                    ) {
                        FilledTonalIconButton(
                            onClick=onImport,enabled=!state.busy,shape=CircleShape,
                            modifier=Modifier.size(48.dp).testTag("import-kpack"),
                            colors=IconButtonDefaults.filledTonalIconButtonColors(
                                containerColor=colors.onSurface.copy(alpha=0.08f),contentColor=colors.onSurface),
                        ) { UiIcon(R.drawable.pr_add,"Import knowledge pack") }
                        SecondaryAction(if(controls) "Done" else "Filters",{controls=!controls},
                            Modifier.testTag("query-controls-toggle"),icon=R.drawable.pr_sliders)
                        Spacer(Modifier.weight(1f))
                        val answering=state.busy && state.submission!=null
                        FilledIconButton(
                            onClick=if(answering) onCancel else onAsk,
                            enabled=answering || (question.isNotBlank() && !state.busy),
                            shape=CircleShape,
                            colors=IconButtonDefaults.filledIconButtonColors(
                                containerColor=colors.primary,contentColor=colors.onPrimary,
                                disabledContainerColor=colors.onSurface.copy(alpha=0.09f),
                                disabledContentColor=colors.onSurface.copy(alpha=0.5f)),
                            modifier=Modifier.size(48.dp).testTag(if(answering) "query-cancel" else "query-submit"),
                        ) {
                            UiIcon(if(answering) R.drawable.pr_stop else R.drawable.pr_send,
                                if(answering) "Stop answer" else "Send question")
                        }
                    }''' + s[end:]
s=replace_once(s, "@Composable fun ChatScreen", r'''private val CitationMarker = Regex("""\[(S[1-9][0-9]*)]""")

@Composable fun ChatScreen''')
chat.write_text(s,encoding="utf-8")

main = code / "MainActivity.kt"
s = main.read_text(encoding="utf-8")
s = replace_once(s, "import androidx.compose.foundation.layout.Column", """import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column""")
s = replace_once(s, "import androidx.compose.runtime.Composable", """import androidx.compose.runtime.Composable
import androidx.compose.runtime.key""")
start = s.index('                    } else Column(Modifier.testTag("product-body")')
end = s.index('\n                }\n                }\n                }', start)
s=s[:start]+'''                    } else {
                        val requested=state.detailRequest
                        val pageTitle=when {
                            checkingAssets -> "Local model & files"
                            canonical!=null -> "Source"
                            requested!=null -> "Pack details"
                            else -> "Knowledge packs"
                        }
                        val backTag=when {
                            checkingAssets -> "local-assets-back"
                            canonical!=null -> "source-back-answer"
                            requested!=null -> "details-back-packs"
                            else -> "packs-back-answer"
                        }
                        val onBack:()->Unit={
                            when {
                                checkingAssets -> checkingAssets=false
                                canonical!=null -> { sourceEvidenceId=null; sourceResultId=null }
                                requested!=null -> model.closeDetails()
                                else -> managing=false
                            }
                        }
                        val onCopy:(()->Unit)?=canonical?.let { record ->
                            {
                                getSystemService(ClipboardManager::class.java)
                                    .setPrimaryClip(ClipData.newPlainText("Source passage",record.canonicalText))
                            }
                        }
                        Column(Modifier.fillMaxSize()) {
                            DetailToolbar(pageTitle,backTag,
                                if(canonical!=null) "Back to answer" else "Back",onBack,
                                enabled=!state.busy,onCopy=onCopy)
                            key(checkingAssets,sourceResultId,sourceEvidenceId,requested) {
                                Column(
                                    Modifier.testTag("product-body").weight(1f).fillMaxWidth()
                                        .verticalScroll(rememberScrollState()).padding(horizontal=20.dp,vertical=18.dp),
                                    verticalArrangement=Arrangement.spacedBy(12.dp),
                                ) {
                                    when {
                                        checkingAssets -> LocalAssetsScreen(
                                            state.localAssets,state.busy,model::checkLocalAssets,state.localAssetImport,state.message,
                                            onImport={slot->selectedAssetSlot=slot.name;assetPicker.launch(arrayOf("*/*"))},
                                            onCancelImport=model::cancelLocalAssetImport,
                                        )
                                        canonical!=null -> SourceScreen(canonical)
                                        requested!=null -> {
                                            if(state.busy) Text("Checking this pack…")
                                            state.detailsError?.let {
                                                Text("Couldn’t open this pack’s details.",modifier=Modifier.testTag("pack-details-error"))
                                            }
                                            state.details?.let { details ->
                                                val row=state.installed.singleOrNull { it.identity==requested }
                                                PackDetailsScreen(details,title=row?.let(::displayPackName) ?: details.name) {
                                                    row?.let {
                                                        Text(if(it.active) "Currently active" else "Currently inactive")
                                                        if(it.trust=="DEVELOPMENT_UNSIGNED") Text("Publisher unverified")
                                                        PackControls(it,model,state.busy)
                                                    }
                                                }
                                            }
                                        }
                                        else -> {
                                            SecondaryAction("Import a pack",{picker.launch(arrayOf("*/*"))},
                                                Modifier.testTag("packs-import"),enabled=!state.busy,icon=R.drawable.pr_add)
                                            if(state.busy) Text("Updating packs…",modifier=Modifier.semantics { liveRegion=LiveRegionMode.Polite })
                                            friendlyOperationMessage(state.message)?.let {
                                                Text(it,modifier=Modifier.testTag("operation-status").semantics { liveRegion=LiveRegionMode.Polite })
                                            }
                                            if(state.installed.isEmpty()) Text("No packs installed.")
                                            state.installed.forEach { pack ->
                                                val status=if(pack.active) "Active" else "Installed"
                                                NavigationRow(displayPackName(pack),R.drawable.pr_packs,
                                                    {model.inspectPack(pack.id,pack.version,pack.hash)},
                                                    Modifier.testTag("details-${pack.tag}"),
                                                    subtitle="$status · Version ${pack.version}",enabled=!state.busy)
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }'''+s[end:]
prefix = s.index("/** Both list/details")
s = s[:prefix] + '''/** Changes go through the existing pack activation and confirmation paths. */
@Composable private fun PackControls(pack:PackRow,model:PackRagViewModel,busy:Boolean) {
    if(pack.active) {
        SecondaryAction("Turn off this pack",{model.deactivate(pack.id)},Modifier.testTag("deactivate-${pack.tag}"),enabled=!busy)
        if(pack.previous!=null) TextButton(onClick={model.rollback(pack.id)},enabled=!busy,
            modifier=Modifier.heightIn(min=48.dp).testTag("rollback-${pack.tag}")) { Text("Use previous version") }
    } else ProductButton(onClick={model.activate(pack.id,pack.version)},enabled=!busy,
        modifier=Modifier.testTag("activate-${pack.tag}")) { Text("Use this pack") }
    TextButton(onClick={model.requestRemove(pack.id,pack.version)},enabled=!busy,
        modifier=Modifier.heightIn(min=48.dp).testTag("remove-${pack.tag}")) { Text("Remove pack") }
}
'''
main.write_text(s,encoding="utf-8")

assets=code/"LocalAssetsScreen.kt"
s=assets.read_text(encoding="utf-8")
s=replace_once(s, '    Text("Local model & files",style=MaterialTheme.typography.titleLarge,modifier=Modifier.testTag("local-assets-title").semantics { heading() })\n','')
s=replace_once(s, '''    ProductButton(onClick=onCheck,enabled=!busy,modifier=Modifier.testTag("local-assets-check")) { Text(if(busy && importing==null) "Checking files…" else "Check local files") }''',
    '''    SecondaryAction(if(busy && importing==null) "Checking files…" else "Check files",onCheck,
        Modifier.testTag("local-assets-check"),enabled=!busy)''')
s=replace_once(s, '''        ProductButton(onClick={onImport(slot)},enabled=!busy,modifier=Modifier.testTag("local-asset-import-${slot.name}")){
            Text(if(status.condition==LocalAssetCondition.VERIFIED) "Replace file" else "Choose file")
        }''', '''        SecondaryAction(if(status.condition==LocalAssetCondition.VERIFIED) "Replace file" else "Choose file",
            {onImport(slot)},Modifier.testTag("local-asset-import-${slot.name}"),enabled=!busy,icon=R.drawable.pr_add)''')
assets.write_text(s,encoding="utf-8")

viewer=root/"product/android/source-viewer/src/main/java/org/packrag/sources/SourceScreens.kt"
s=viewer.read_text(encoding="utf-8")
s=replace_once(s, "fun SourceScreen(value: SourceRecord, onCopy: (() -> Unit)? = null)", "fun SourceScreen(value: SourceRecord)")
s=replace_once(s, '''        if (onCopy != null) {
            TextButton(onClick = onCopy, modifier = Modifier.heightIn(min = 48.dp).testTag("copy-source")) {
                Text("Copy passage")
            }
        }
''','')
viewer.write_text(s,encoding="utf-8")

test=root/"product/android/app/src/androidTest/java/org/packrag/product/PolishedAppUiTest.kt"
s=test.read_text(encoding="utf-8")
s=s.replace('onNodeWithTag("copy-source").performScrollTo().assertIsDisplayed()', 'onNodeWithTag("copy-source").assertIsDisplayed()')
s=s.replace('click("source-back-answer", scroll = true)', 'click("source-back-answer")')
test.write_text(s,encoding="utf-8")
print("Reused the compact glyph controls and source toolbar with the original neutral palette.")

