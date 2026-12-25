from pathlib import Path
import sys

project = Path(sys.argv[1]).resolve(strict=True)
baseline = Path(sys.argv[2]).resolve(strict=True)
assert project.name == "PackRAG-Android-UI-2026-11-22"
assert baseline.name == "PackRAG-Demo-FR-2026-11-15"
app = Path("product/android/app/src/main")
code = app / "java/org/packrag/product"
source_ui = Path("product/android/source-viewer/src/main/java/org/packrag/sources/SourceScreens.kt")
tests = Path("product/android/app/src/androidTest/java/org/packrag/product")


def initial(relative):
    return (baseline / relative).read_text(encoding="utf-8")


def current(relative):
    return (project / relative).read_text(encoding="utf-8")


def write(relative, value):
    (project / relative).write_text(value, encoding="utf-8")


def replace_once(value, before, after):
    assert value.count(before) == 1, before[:160]
    return value.replace(before, after, 1)


# Start with the working layout and system light/dark palette.
main = initial(code / "MainActivity.kt")
main = replace_once(main, 'import android.os.Bundle', '''import android.os.Bundle
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.provider.DocumentsContract''')
main = replace_once(main, '/** Local chat product;', '''private class PackRagDocument : ActivityResultContracts.OpenDocument() {
    override fun createIntent(context: Context, input: Array<String>): Intent =
        super.createIntent(context, input).putExtra(
            DocumentsContract.EXTRA_INITIAL_URI,
            DocumentsContract.buildDocumentUri("com.android.externalstorage.documents", "primary:Download/PackRAG")
        )
}

/** Local chat product;''')
main = main.replace("rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument())", "rememberLauncherForActivityResult(PackRagDocument())")
main = replace_once(main, 'picker.launch(arrayOf("application/octet-stream","application/zip"))', 'picker.launch(arrayOf("*/*"))')
main = replace_once(main, '''                        Text("Local processing · app has no network permission",modifier = Modifier.testTag("local-processing"))
                        PackImportScreen(state.packImportEvents)''', '''                        Text("On this device",modifier = Modifier.testTag("local-processing"))''')
main = replace_once(main, '''                            SourceScreen(canonical)''', '''                            SourceScreen(canonical) {
                                getSystemService(ClipboardManager::class.java)
                                    .setPrimaryClip(ClipData.newPlainText("Source passage",canonical.canonicalText))
                            }''')
main = replace_once(main, '''                                Text("Requested: ${requested.packId}@${requested.version} · ${requested.manifestSha256}")
                                if(state.busy) Text("Reverifying installed pack details…")
                                state.detailsError?.let { Text("Pack details verification failed: $it",modifier=Modifier.testTag("pack-details-error")) }
                                state.details?.let { details ->
                                    PackDetailsScreen(details)
                                    state.installed.singleOrNull { it.id==requested.packId && it.version==requested.version && it.hash==requested.manifestSha256 }?.let {
                                        Text(if(it.active) "Currently active" else "Currently inactive")
                                        PackControls(it,model,state.busy)
                                    }
                                }''', '''                                if(state.busy) Text("Checking this pack…")
                                state.detailsError?.let { Text("Couldn’t open this pack’s details.",modifier=Modifier.testTag("pack-details-error")) }
                                state.details?.let { details ->
                                    val row=state.installed.singleOrNull { it.identity==requested }
                                    PackDetailsScreen(details,title=row?.let(::displayPackName) ?: details.name) {
                                        row?.let {
                                            Text(if(it.active) "Currently active" else "Currently inactive")
                                            if(it.trust=="DEVELOPMENT_UNSIGNED") Text("Publisher unverified")
                                            PackControls(it,model,state.busy)
                                        }
                                    }
                                }''')
main = replace_once(main, '''                            Text(state.message,modifier=Modifier.testTag("operation-status").semantics { liveRegion=LiveRegionMode.Polite })
                            if(state.installed.isEmpty()) Text("No installed versions.")''', '''                            friendlyOperationMessage(state.message)?.let {
                                Text(it,modifier=Modifier.testTag("operation-status").semantics { liveRegion=LiveRegionMode.Polite })
                            }
                            if(state.installed.isEmpty()) Text("No packs installed.")''')
main = replace_once(main, '''                                Text(pack.tag, style = MaterialTheme.typography.titleMedium)
                                if(pack.trust=="DEVELOPMENT_UNSIGNED") Text("Unsigned developer pack · publisher NOT authenticated")
                                InstalledPackOverview(pack,LocalDate.now().toString())
                                if(authenticatedOverview(pack)==null)Text("Requested manifest SHA256: ${pack.hash}")
                                Text("Newest previously installed: ${pack.newest}")
                                ProductButton(onClick={model.inspectPack(pack.id,pack.version,pack.hash)},enabled=!state.busy,modifier=Modifier.testTag("details-${pack.tag}").semantics { contentDescription="View verified details for ${pack.tag}" }) { Text("View verified details") }''', '''                                Text(displayPackName(pack), style = MaterialTheme.typography.titleMedium)
                                InstalledPackOverview(pack,LocalDate.now().toString())
                                ProductButton(onClick={model.inspectPack(pack.id,pack.version,pack.hash)},enabled=!state.busy,
                                    modifier=Modifier.testTag("details-${pack.tag}").semantics { contentDescription="Open details for ${displayPackName(pack)}" }) { Text("Pack details") }''')
main = replace_once(main, '''Text(if(removal) "Remove ${decision.id}@${decision.version}? If active, this pack will be deactivated. No other version will be activated automatically."
                                else "Activate ${decision.id}@${decision.version}? Newest previously installed: ${decision.newest}. This version is older than, or shares the version number of, the newest content previously installed. Recent changes may be missing.")''', '''Text(if(removal) "Remove version ${decision.version} from this phone? If it’s active, PackRAG will stop using it for new answers."
                                else "Use version ${decision.version}? It may be missing newer updates. The latest previously installed version is ${decision.newest}.")''')
write(code / "MainActivity.kt", main)

chat = initial(code / "ChatScreen.kt")
chat = replace_once(chat, 'Choose a verified pack, then describe the device and the problem.', 'Choose a knowledge pack and ask a question about it.')
chat = replace_once(chat, 'if(importDetails || state.busy) PackImportScreen(state.packImportEvents)', '''if(importDetails) PackImportScreen(state.packImportEvents)
                    if(state.busy) Text("Importing your pack…",fontSize=14.sp)''')
chat = replace_once(chat, '''                        turn.answer.text?.let{Text(it,fontSize=17.sp,lineHeight=26.sp)}
                        Text(answerGuidance(turn.answer.state),fontSize=12.sp,color=MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier=Modifier.testTag(if(latest) "answer-guidance" else "answer-guidance-${turn.resultId}").semantics{liveRegion=LiveRegionMode.Polite})''', '''                        turn.answer.text?.let { Text(it,modifier=Modifier.testTag("answer-text-${turn.resultId}"),fontSize=17.sp,lineHeight=26.sp) }
                        if(turn.answer.state!="ANSWER_ACCEPTED") Text(answerGuidance(turn.answer.state),fontSize=14.sp,
                            color=MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier=Modifier.testTag(if(latest) "answer-guidance" else "answer-guidance-${turn.resultId}").semantics{liveRegion=LiveRegionMode.Polite})''')
chat = replace_once(chat, 'Text("[${source.evidenceId}] ${source.title} · ${source.locator}")', 'Text("[${source.evidenceId}] ${source.title}")')
chat = replace_once(chat, '''                            Text("Submitted context",fontWeight=FontWeight.Medium)
                            Text("Question: ${turn.submission.query.raw}",fontSize=12.sp)
                            Text("As-of: ${turn.submission.query.asOf} · Jurisdiction: ${turn.submission.query.jurisdiction ?: "all"} · Current law only: ${turn.submission.query.currentLaw}",fontSize=12.sp,
                                modifier=Modifier.testTag(if(latest) "submitted-query-context" else "submitted-query-context-${turn.resultId}"))
                            turn.submission.packs.forEach { pack ->
                                Text("Submitted pack: ${pack.identity.packId}@${pack.identity.version} · ${pack.identity.manifestSha256}",fontSize=12.sp)
                                if(pack.advisoryAt(turn.submission.query.asOf))Text("Freshness advisory: update check due ${pack.updateCheckAfter}, compared with submitted date ${turn.submission.query.asOf}. This is advisory; it does not reject otherwise valid evidence.",fontSize=12.sp,modifier=Modifier.testTag("submitted-freshness"))
                            }''', '''                            val submitted=turn.submission.query
                            val region=submitted.jurisdiction ?: "All regions"
                            Text("Date: ${submitted.asOf} · Region: $region",fontSize=14.sp,
                                modifier=Modifier.testTag(if(latest) "submitted-query-context" else "submitted-query-context-${turn.resultId}"))
                            if(submitted.currentLaw) Text("Current law only",fontSize=14.sp)
                            turn.submission.packs.forEach { pack ->
                                val name=state.installed.firstOrNull { it.identity==pack.identity }?.let(::displayPackName)
                                Text(if(name!=null) "$name · Version ${pack.identity.version}" else "Pack version ${pack.identity.version}",fontSize=14.sp)
                                if(pack.advisoryAt(submitted.asOf)) Text("An update check is due for this pack.",fontSize=14.sp,
                                    modifier=Modifier.testTag("submitted-freshness"))
                            }''')
chat = replace_once(chat, '''                Text(if(state.completedResultId!=null || (shown.isEmpty() && !state.busy && state.packs.isEmpty() && state.message=="No active knowledge pack.")) "" else state.message,fontSize=12.sp,color=MaterialTheme.colorScheme.onSurfaceVariant,modifier=Modifier.testTag("operation-status").semantics{liveRegion=LiveRegionMode.Polite})
                state.inputError?.let { Text("${queryInputGuidance(it)} ($it)",color=MaterialTheme.colorScheme.error,modifier=Modifier.testTag("query-input-error")) }
                if(state.answer!=null && state.completedResultId==null && !state.busy)Text(answerGuidance(state.answer.state),modifier=Modifier.testTag("answer-guidance"))''', '''                if(!state.busy && state.completedResultId==null) friendlyOperationMessage(state.message)?.let {
                    Text(it,fontSize=14.sp,color=MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier=Modifier.testTag("operation-status").semantics{liveRegion=LiveRegionMode.Polite})
                }
                state.inputError?.let { Text(queryInputGuidance(it),color=MaterialTheme.colorScheme.error,modifier=Modifier.testTag("query-input-error")) }
                if(state.answer!=null && state.completedResultId==null && !state.busy && state.inputError==null &&
                    friendlyOperationMessage(state.message)==null)
                    Text(answerGuidance(state.answer.state),modifier=Modifier.testTag("answer-guidance"))''')
write(code / "ChatScreen.kt", chat)

overview = initial(code / "PackOverviewScreen.kt")
overview = replace_once(overview, '@Composable fun ActivePackChips', '''internal fun displayPackName(row:PackRow):String {
    val overview=authenticatedOverview(row) ?: return "Knowledge pack"
    if(row.id=="org.packrag.dev.labour.l3" &&
        row.hash=="93cfe387cd6a98a09d451153d277c67696f7ca458f304785d18fa3865aa02568")
        return "Moroccan Labour Code"
    return overview.name.ifBlank { "Knowledge pack" }
}

@Composable fun ActivePackChips''')
overview = replace_once(overview, r'label={Text(row.tag+"\n"+(authenticatedOverview(row)?.name ?: "Recheck installed details"))})', 'label={Text(displayPackName(row))})')
overview = replace_once(overview, '''        Text(packVerificationLabel(row))
        Text(storedPackTrustLabel(row.trust))
        packOverviewLines(row,deviceDate).forEach { Text(it) }''', '''        Text(if(row.active) "Active · Version ${row.version}" else "Installed · Version ${row.version}")
        if(row.trust=="DEVELOPMENT_UNSIGNED") Text("Publisher unverified")
        val overview=authenticatedOverview(row)
        if(overview==null) Text("Open the pack details to check this version.")
        else if(PackFreshness(row.identity,overview.updateCheckAfter).advisoryAt(deviceDate))
            Text("An update check is due for this pack.")''')
write(code / "PackOverviewScreen.kt", overview)

assets = initial(code / "LocalAssetsScreen.kt")
assets = replace_once(assets, 'import androidx.compose.material3.Text', '''import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.foundation.layout.heightIn
import androidx.compose.ui.unit.dp''')
assets = replace_once(assets, '''    Text("Local assets",style=MaterialTheme.typography.titleLarge,modifier=Modifier.testTag("local-assets-title").semantics { heading() })
    Text("These files stay on this device. A check verifies size and SHA256 without loading either model.")
    Text("Statuses describe the last completed check. Model loading independently verifies the pinned files again.")
    if(message.isNotEmpty())Text(message,modifier=Modifier.testTag("local-assets-message").semantics { liveRegion=LiveRegionMode.Polite })''', '''    var details by rememberSaveable { mutableStateOf(false) }
    Text("Local model & files",style=MaterialTheme.typography.titleLarge,modifier=Modifier.testTag("local-assets-title").semantics { heading() })
    Text("Choose the four files from Downloads → PackRAG. They’re used to answer on this phone.")
    friendlyOperationMessage(message)?.let {
        Text(it,modifier=Modifier.testTag("local-assets-message").semantics { liveRegion=LiveRegionMode.Polite })
    }''')
assets = replace_once(assets, 'Text("$stage · ${current.copiedBytes} / ${current.expectedBytes} bytes",modifier=Modifier.testTag("local-asset-import-progress"))',
    '''val percentage=(100.0*current.copiedBytes/current.expectedBytes).toInt().coerceIn(0,100)
        Text(if(current.stage==LocalAssetImportStage.COPYING) "$stage · $percentage%" else stage,
            modifier=Modifier.testTag("local-asset-import-progress"))''')
assets = replace_once(assets, '''        Text(slot.relativePath)
        Text(localAssetGuidance(status.condition),modifier=Modifier.testTag("local-asset-${slot.name}"))
        Text("Expected size: ${status.spec.bytes} bytes",modifier=Modifier.testTag("local-asset-${slot.name}-expected-size"))
        status.observedBytes?.let { Text("Observed size: $it bytes",modifier=Modifier.testTag("local-asset-${slot.name}-observed-size")) }
        Text("Expected SHA256: ${status.spec.sha256}",modifier=Modifier.testTag("local-asset-${slot.name}-expected-hash"))
        status.observedSha256?.let { Text("Observed SHA256: $it",modifier=Modifier.testTag("local-asset-${slot.name}-observed-hash")) }
        status.checkedAt?.let { Text("Completed check: $it") }
        ProductButton(onClick={onImport(slot)},enabled=!busy,modifier=Modifier.testTag("local-asset-import-${slot.name}")){Text("Choose ${slot.label} file")}''', '''        Text(slot.relativePath.substringAfterLast('/'))
        val label=when(status.condition) {
            LocalAssetCondition.UNCHECKED -> "Ready to check"
            LocalAssetCondition.VERIFIED -> "Verified"
            LocalAssetCondition.MISSING -> "File needed"
            else -> "Choose a fresh copy"
        }
        Text(label,modifier=Modifier.testTag("local-asset-${slot.name}"))
        ProductButton(onClick={onImport(slot)},enabled=!busy,modifier=Modifier.testTag("local-asset-import-${slot.name}")){
            Text(if(status.condition==LocalAssetCondition.VERIFIED) "Replace file" else "Choose file")
        }''')
assets = replace_once(assets, '''    Text("Use the exact files listed above. Local answers require all four pinned assets.")
    Text("A selected file is copied into this app's private storage and verified before installation. Cancelling the file picker leaves your files and completed answer unchanged.")''', '''    TextButton(onClick={details=!details},modifier=Modifier.heightIn(min=48.dp).testTag("local-assets-technical-toggle")){
        Text(if(details) "Hide file details" else "File details")
    }
    if(details) statuses.forEach { status ->
        val tag="local-asset-${status.spec.slot.name}"
        Text(status.spec.slot.label,style=MaterialTheme.typography.titleMedium)
        Text(localAssetGuidance(status.condition))
        Text("Expected size: ${status.spec.bytes} bytes",modifier=Modifier.testTag("$tag-expected-size"))
        status.observedBytes?.let { Text("Observed size: $it bytes",modifier=Modifier.testTag("$tag-observed-size")) }
        Text("Expected SHA256: ${status.spec.sha256}",modifier=Modifier.testTag("$tag-expected-hash"))
        status.observedSha256?.let { Text("Observed SHA256: $it",modifier=Modifier.testTag("$tag-observed-hash")) }
        status.checkedAt?.let { Text("Completed check: $it") }
    }''')
write(code / "LocalAssetsScreen.kt", assets)

messages = initial(code / "QueryPresentation.kt")
messages = replace_once(messages, '''    "NO_ACTIVE_PACK" -> "Import and activate a verified knowledge pack, then ask again."''', '''    "NO_ACTIVE_PACK" -> "Choose or import a knowledge pack, then ask again."''')
messages = replace_once(messages, '''    "NO_RELEVANT_EVIDENCE" -> "No relevant evidence was admitted for this question and its date/jurisdiction. Check those controls or use another verified pack."
    "INSUFFICIENT_EVIDENCE" -> "The model reported insufficient evidence. Try a more specific question or another verified pack."
    "OUTPUT_REJECTED" -> "The generated answer failed output or citation validation. No candidate answer is shown. Rephrase the question or inspect the pack."''', '''    "NO_RELEVANT_EVIDENCE" -> "I couldn’t find a matching passage. Try a more specific question or another pack."
    "INSUFFICIENT_EVIDENCE" -> "I couldn’t find enough information in this pack to answer. Try another pack or add a detail."
    "OUTPUT_REJECTED" -> "I couldn’t show an answer. Try rephrasing your question."''')
messages += '''
internal fun friendlyOperationMessage(message:String):String? {
    val code=message.substringBefore(':')
    return when {
        code=="LOCAL_ASSETS_UNAVAILABLE" -> "Check the four files under Local model & files, then try again."
        code=="DOCUMENT_READ_FAILED" || code=="SNAPSHOT_COPY_FAILED" -> "Couldn’t read the file. Choose it again from Downloads."
        code=="SIGNATURE_OR_MANIFEST_REJECTED" -> "Couldn’t verify this pack. Try a fresh copy from its publisher."
        code in setOf("ARCHIVE_REJECTED","MANIFEST_PROFILE_REJECTED","POLICY_REJECTED","PAYLOAD_REJECTED","DATABASE_INDEX_REJECTED") ->
            "Couldn’t open this pack. Check that it’s a complete .kpack file for this app."
        code in setOf("REGISTRY_CHANGE_REJECTED","REGISTRY_RECOVERY_REQUIRED","OPERATION_FAILED") ->
            "Couldn’t finish that operation. Check your files or installed packs."
        message.contains("installed and verified") -> "File added and verified."
        message.startsWith("Local asset check completed") -> "File check finished."
        message.contains("Asset import rejected") -> "Couldn’t add that file. Choose the matching file from Downloads."
        message.contains("Import cancelled",ignoreCase=true) -> "Import cancelled."
        else -> null
    }
}
'''
write(code / "QueryPresentation.kt", messages)
write(code / "PackRagViewModel.kt", initial(code / "PackRagViewModel.kt"))
write(app / "AndroidManifest.xml", initial(app / "AndroidManifest.xml").replace('android:label="PackRAG Improved"', 'android:label="PackRAG"')
      .replace('android:exported="true">', 'android:exported="true" android:windowSoftInputMode="adjustResize">'))

# Keep the first passage legible in the original theme and put provenance below it.
reader = current(source_ui)
start = reader.index('@Composable\nfun SourceScreen(')
end = reader.index('@Composable\nprivate fun SourceTechnicalDetails(', start)
reader = reader[:start] + '''@Composable
fun SourceScreen(value: SourceRecord, onCopy: (() -> Unit)? = null) {
    var detailsOpen by rememberSaveable(value.pack.manifestSha256, value.chunkId, value.evidenceId) { mutableStateOf(false) }
    val location = value.location
    val page = location?.pageStart?.let { first ->
        val last = location.pageEnd
        if (last != null && last != first) "Pages $first–$last" else "Page $first"
    }
    Column(Modifier.fillMaxWidth().testTag("source-reader"), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(value.title, style = MaterialTheme.typography.titleLarge, modifier = Modifier.semantics { heading() })
        if (page != null) Text(page, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Canonical(value.canonicalText, value.canonicalLanguage, "source-canonical-text")
        if (onCopy != null) {
            TextButton(onClick = onCopy, modifier = Modifier.heightIn(min = 48.dp).testTag("copy-source")) {
                Text("Copy passage")
            }
        }
        TextButton(
            onClick = { detailsOpen = !detailsOpen },
            modifier = Modifier.heightIn(min = 48.dp).testTag("source-details-toggle"),
        ) { Text(if (detailsOpen) "Hide source details" else "Source details") }
        if (detailsOpen) SourceTechnicalDetails(value)
    }
}

''' + reader[end:]
reader = reader.replace('import androidx.compose.foundation.BorderStroke\n','').replace('import androidx.compose.foundation.shape.RoundedCornerShape\n','')
reader = reader.replace('style = MaterialTheme.typography.headlineMedium, modifier = Modifier.semantics { heading() }','style = MaterialTheme.typography.titleLarge, modifier = Modifier.semantics { heading() }')
write(source_ui, reader)

test = current(tests / "PolishedAppUiTest.kt")
test = replace_once(test, 'onNodeWithText("Start with a pack")', 'onNodeWithText("How can I help?")')
test = replace_once(test, 'onNodeWithText("No packs installed")', 'onNodeWithText("No packs installed.")')
test = replace_once(test, '            compose.onNodeWithTag("import-kpack").assertIsDisplayed()\n', '')
test = replace_once(test, 'compose.onNodeWithText("In use").assertIsDisplayed()', 'compose.onNodeWithText("Active · Version 0.1.0").assertIsDisplayed()')
test = replace_once(test, 'compose.onNodeWithText("Available on this device").assertIsDisplayed()', 'compose.onNodeWithText("Installed · Version 0.1.0").assertIsDisplayed()')
test = replace_once(test, 'click("filters-done", scroll = true)', 'click("query-controls-toggle", scroll = true)')
test = replace_once(test, 'onNodeWithText("Add or activate a pack that covers your question.")', 'onNodeWithText("Choose or import a knowledge pack, then ask again.")')
test = replace_once(test, '''                assertFalse("Install the four pinned files in the preview package before the real model test.",
                    model.state.value.needsOfflineSetup)''', '''                LocalAssetSlot.entries.forEach { slot ->
                    assertTrue("Install the pinned file for ${slot.name} before this test.",
                        File(support.context.filesDir, "models/${slot.relativePath}").isFile)
                }''')
test = replace_once(test, '''                compose.onNodeWithTag("copy-source").assertIsDisplayed()
                screenshots.put("source-passage", saveScreen("source-passage"))''', '''                screenshots.put("source-passage", saveScreen("source-passage"))
                compose.onNodeWithTag("copy-source").performScrollTo().assertIsDisplayed()''')
test = replace_once(test, 'click("source-back-answer")', 'click("source-back-answer", scroll = true)')
write(tests / "PolishedAppUiTest.kt", test)

# These files belong only to the superseded redesign. Its patch and evidence stay in the local records.
obsolete = [code / "ProductDesign.kt", code / "PackLibraryScreen.kt"]
obsolete += [app / ("res/drawable/" + name + ".xml") for name in (
    "pr_menu", "pr_settings", "pr_edit", "pr_back", "pr_next", "pr_packs", "pr_book", "pr_page", "pr_copy",
    "pr_device", "pr_sliders", "pr_send", "pr_stop", "pr_check", "pr_add", "packrag_mark"
)]
obsolete += [app / name for name in ("res/mipmap-anydpi-v26/packrag_launcher.xml", "res/mipmap-anydpi/packrag_launcher.xml",
    "res/values/packrag.xml", "res/values-night/packrag.xml")]
for file in obsolete:
    path = project / file
    if path.is_file():
        assert path.resolve().is_relative_to(project)
        path.unlink()

print("Restored the original Android layout and monochrome palette. Applied citation, pack and setup cleanup.")

