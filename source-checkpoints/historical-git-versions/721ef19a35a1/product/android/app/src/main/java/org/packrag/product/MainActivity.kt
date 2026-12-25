package org.packrag.product

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import java.io.File
import java.util.UUID
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.TextButton
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import org.packrag.model.SourceRecord

/** Buffered Android walking slice. Full screens/lifecycle hardening are M3/M4. */
class MainActivity : ComponentActivity() {
    private val model by viewModels<PackRagViewModel> { object : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T {
            require(modelClass == PackRagViewModel::class.java)
            val testId = intent.getStringExtra("packrag.debug.uiTestId")
            val root = if(testId == null) File(filesDir,"packs") else {
                require(BuildConfig.DEBUG) { "Test registry override is debug-only" }
                require(UUID.fromString(testId).toString() == testId)
                File(filesDir,"ui-tests/$testId").also { require(it.canonicalPath.startsWith(File(filesDir,"ui-tests").canonicalPath+File.separator)) }
            }
            return PackRagViewModel(application,root) as T
        }
    } }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val state by model.state.collectAsStateWithLifecycle()
            var question by remember { mutableStateOf("") }
            var source by remember { mutableStateOf<SourceRecord?>(null) }
            var managing by remember { mutableStateOf(false) }
            val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri -> if (uri != null) model.importPack(uri) }
            MaterialTheme {
                Surface {
                    state.decision?.let { decision ->
                        val removal = decision.kind == "REMOVE"
                        AlertDialog(onDismissRequest = { if(!state.busy) model.cancelDecision() },
                            title = { Text(if(removal) "Remove installed version?" else "Older content") },
                            text = { Text(if(removal) "Remove ${decision.id}@${decision.version}? If active, this pack will be deactivated. No other version will be activated automatically."
                                else "Activate ${decision.id}@${decision.version}? Newest previously installed: ${decision.newest}. This version is older than, or shares the version number of, the newest content previously installed. Recent changes may be missing.") },
                            confirmButton = { TextButton(onClick = model::confirmDecision, enabled = !state.busy, modifier = Modifier.testTag("confirm-pack-change")) { Text(if(removal) "Remove version" else "Activate older content") } },
                            dismissButton = { TextButton(onClick = model::cancelDecision, enabled = !state.busy, modifier = Modifier.testTag("cancel-pack-change")) { Text("Cancel change") } })
                    }
                    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp)) {
                        Text("PackRAG", style = MaterialTheme.typography.headlineMedium)
                        val canonical = source
                        if (canonical != null) {
                            Button(onClick = { source = null }) { Text("Back to answer") }
                            Text(canonical.title, style = MaterialTheme.typography.titleLarge)
                            Text("${canonical.publisher} · ${canonical.locator}")
                            Text("${canonical.pack.packId}@${canonical.pack.version}")
                            Text(canonical.canonicalText)
                        } else if(managing) {
                            Button(onClick = { managing = false }) { Text("Back to answer") }
                            Text("Installed packs", style = MaterialTheme.typography.titleLarge)
                            Text(state.message)
                            if(state.installed.isEmpty()) Text("No installed versions.")
                            state.installed.forEach { pack ->
                                Text(pack.tag, style = MaterialTheme.typography.titleMedium)
                                Text(if(pack.active) "Active · verified" else if(pack.trust == "VERIFIED") "Inactive · verified at install; rechecked before activation" else "Inactive · verification failed")
                                Text("Manifest SHA256: ${pack.hash}")
                                Text("Newest previously installed: ${pack.newest}")
                                if(pack.active) {
                                    Button(onClick = { model.deactivate(pack.id) }, enabled = !state.busy, modifier = Modifier.testTag("deactivate-${pack.tag}")) { Text("Deactivate") }
                                    if(pack.previous != null) Button(onClick = { model.rollback(pack.id) }, enabled = !state.busy, modifier = Modifier.testTag("rollback-${pack.tag}")) { Text("Roll back to ${pack.previous}") }
                                } else Button(onClick = { model.activate(pack.id,pack.version) }, enabled = !state.busy, modifier = Modifier.testTag("activate-${pack.tag}")) { Text("Activate") }
                                Button(onClick = { model.requestRemove(pack.id,pack.version) }, enabled = !state.busy, modifier = Modifier.testTag("remove-${pack.tag}")) { Text("Remove") }
                            }
                        } else {
                            Text(state.message)
                            state.packs.forEach { Text(it) }
                            Button(onClick = { picker.launch(arrayOf("application/octet-stream", "application/zip")) }, enabled = !state.busy) { Text("Import signed KPack") }
                            Button(onClick = { source = null; managing = true }, enabled = !state.busy) { Text("Manage packs") }
                            OutlinedTextField(value = question, onValueChange = { question = it }, label = { Text("Question") }, enabled = true)
                            Row {
                                Button(onClick = { model.ask(question) }, enabled = question.isNotBlank()) { Text("Ask") }
                                if (state.busy) Button(onClick = model::cancel) { Text("Cancel") }
                            }
                            state.answer?.text?.let { Text(it) }
                            state.answer?.sources?.forEach { record ->
                                Button(onClick = { source = record }) { Text("[${record.evidenceId}] ${record.title} · ${record.locator}") }
                            }
                        }
                    }
                }
            }
        }
    }
}
